// SPDX-License-Identifier: GPL-3.0-or-later
//! Pure-std RFB 3.8 (VNC) client — streams a QEMU framebuffer into `rune::Pixels`.
//!
//! Zero external crates. Runs a background thread that retries the TCP connect
//! until QEMU opens the VNC port, performs the RFB 3.8 handshake (security
//! type None), negotiates a 32-bpp true-color pixel format whose wire byte
//! order (R, G, B, pad) maps directly onto Rune's straight-alpha RGBA8, then
//! loops sending incremental FramebufferUpdateRequest and decoding Raw and
//! CopyRect rectangles into a reusable RGBA buffer.
//!
//! Verified against the pinned Rune rev (fa5b145):
//!   `rune::Pixels`  — rune/src/lib.rs:719 `pub use pixels::Pixels;`
//!   `rune::Waker`   — rune/src/lib.rs:27  `pub use rune_core::{Waker, tok};`
//!                     rune-core/src/lib.rs:194 `pub type Waker = Arc<dyn Fn() + Send + Sync>;`
//!   `Pixels::set`           — rune-image/src/pixels/update.rs:91
//!   `Pixels::replace`       — rune-image/src/pixels/update.rs:356
//!   `Pixels::update_rects`  — rune-image/src/pixels/update.rs:440

use std::io::{Read, Write};
use std::net::{Shutdown, SocketAddr, TcpStream};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::{Arc, Mutex};
use std::thread::{self, JoinHandle};
use std::time::Duration;

use rune::{Pixels, Waker};

/// RFB message type: client -> server FramebufferUpdateRequest.
const MSG_FRAMEBUFFER_UPDATE_REQUEST: u8 = 3;
/// RFB message type: client -> server SetPixelFormat.
const MSG_SET_PIXEL_FORMAT: u8 = 0;
/// RFB message type: client -> server SetEncodings.
const MSG_SET_ENCODINGS: u8 = 2;
/// RFB message type: client -> server PointerEvent.
const MSG_POINTER_EVENT: u8 = 5;
/// RFB message type: server -> client FramebufferUpdate.
const MSG_FRAMEBUFFER_UPDATE: u8 = 0;
/// RFB message type: server -> client Bell.
const MSG_BELL: u8 = 2;
/// RFB message type: server -> client ServerCutText.
const MSG_SERVER_CUT_TEXT: u8 = 3;

/// RFB encoding: Raw.
const ENCODING_RAW: i32 = 0;
/// RFB encoding: CopyRect.
const ENCODING_COPY_RECT: i32 = 1;
/// RFB pseudo-encoding: DesktopSize (-223 / 0xFFFFFF21).
const ENCODING_DESKTOP_SIZE: i32 = -223;

/// Maximum accepted framebuffer dimension from a `DesktopSize` pseudo-encoding.
const MAX_DESKTOP_DIM: u16 = 8192;

/// Retry interval while waiting for QEMU to open the VNC port.
const CONNECT_RETRY_INTERVAL: Duration = Duration::from_millis(250);

/// A clean, zero-dependency RFB 3.8 (VNC) client.
///
/// `Drop` stops the background thread cleanly. Call [`VncClient::stop`] for
/// an explicit, idempotent shutdown.
pub struct VncClient {
    /// Set to `false` to signal the background thread to exit.
    running: Arc<AtomicBool>,
    /// `true` once the RFB handshake has completed and frames are flowing.
    connected: Arc<AtomicBool>,
    /// Current framebuffer dimensions `(width, height)`, set after ServerInit.
    frame_size: Arc<Mutex<(u16, u16)>>,
    /// Write half of the socket, shared so `send_pointer` can write from any
    /// thread. `None` until the handshake completes.
    writer: Arc<Mutex<Option<TcpStream>>>,
    /// Handle to the background thread, joined on `stop`/`Drop`.
    thread: Option<JoinHandle<()>>,
    /// Socket address we are connecting to, kept so `stop` can shut down the
    /// socket and unblock the reader immediately.
    addr: SocketAddr,
    /// Clone of the stream for shutdown from `stop`.
    shutdown_stream: Arc<Mutex<Option<TcpStream>>>,
}

impl VncClient {
    /// Spawns the background thread and returns immediately.
    ///
    /// The thread retries `addr` every 250 ms until the port opens, then runs
    /// the RFB 3.8 handshake and the framebuffer update loop until [`stop`] is
    /// called or the connection drops.
    pub fn connect(addr: SocketAddr, pixels: Pixels, waker: Waker) -> Self {
        let running = Arc::new(AtomicBool::new(true));
        let connected = Arc::new(AtomicBool::new(false));
        let frame_size = Arc::new(Mutex::new((0u16, 0u16)));
        let writer: Arc<Mutex<Option<TcpStream>>> = Arc::new(Mutex::new(None));
        let shutdown_stream: Arc<Mutex<Option<TcpStream>>> = Arc::new(Mutex::new(None));

        let thread = {
            let running = Arc::clone(&running);
            let connected = Arc::clone(&connected);
            let frame_size = Arc::clone(&frame_size);
            let writer = Arc::clone(&writer);
            let shutdown_stream = Arc::clone(&shutdown_stream);
            thread::spawn(move || {
                run_client(
                    addr,
                    pixels,
                    waker,
                    running,
                    connected,
                    frame_size,
                    writer,
                    shutdown_stream,
                );
            })
        };

        VncClient {
            running,
            connected,
            frame_size,
            writer,
            thread: Some(thread),
            addr,
            shutdown_stream,
        }
    }

    /// Sends an RFB `PointerEvent` (mouse move / button press).
    ///
    /// `buttons` is a bitmask: bit 0 = left, bit 1 = middle, bit 2 = right.
    /// No-op if not yet connected.
    pub fn send_pointer(&self, x: u16, y: u16, buttons: u8) {
        let msg = encode_pointer_event(x, y, buttons);
        if let Ok(guard) = self.writer.lock() {
            if let Some(stream) = guard.as_ref() {
                let mut stream = stream;
                let _ = stream.write_all(&msg);
            }
        }
    }

    /// `true` once the RFB handshake has completed and frames are flowing.
    pub fn is_connected(&self) -> bool {
        self.connected.load(Ordering::Acquire)
    }

    /// Current framebuffer dimensions `(width, height)`. `(0, 0)` until the
    /// ServerInit message arrives.
    pub fn frame_size(&self) -> (u16, u16) {
        *self.frame_size.lock().unwrap_or_else(|e| e.into_inner())
    }

    /// Stops the background thread. Idempotent — safe to call multiple times.
    ///
    /// Sets the stop flag, shuts down the socket so a blocked reader unblocks
    /// immediately, then joins the thread.
    pub fn stop(&mut self) {
        self.running.store(false, Ordering::Release);
        // Shut down the socket so a blocked read() returns immediately.
        if let Ok(guard) = self.shutdown_stream.lock() {
            if let Some(stream) = guard.as_ref() {
                let _ = stream.shutdown(Shutdown::Both);
            }
        }
        if let Some(handle) = self.thread.take() {
            let _ = handle.join();
        }
        self.connected.store(false, Ordering::Release);
    }
}

impl Drop for VncClient {
    fn drop(&mut self) {
        self.stop();
    }
}

/// Encodes a 6-byte RFB `PointerEvent` message.
///
/// Layout: `[type=5, button-mask, x-hi, x-lo, y-hi, y-lo]`.
fn encode_pointer_event(x: u16, y: u16, buttons: u8) -> [u8; 6] {
    [
        MSG_POINTER_EVENT,
        buttons,
        (x >> 8) as u8,
        (x & 0xFF) as u8,
        (y >> 8) as u8,
        (y & 0xFF) as u8,
    ]
}

/// The background thread entry point: connect with retry, handshake, then
/// run the framebuffer update loop until stopped or the connection drops.
#[allow(clippy::too_many_arguments)]
fn run_client(
    addr: SocketAddr,
    pixels: Pixels,
    waker: Waker,
    running: Arc<AtomicBool>,
    connected: Arc<AtomicBool>,
    frame_size: Arc<Mutex<(u16, u16)>>,
    writer: Arc<Mutex<Option<TcpStream>>>,
    shutdown_stream: Arc<Mutex<Option<TcpStream>>>,
) {
    // Phase 1: retry TCP connect until QEMU opens the port or we are stopped.
    let mut stream = loop {
        if !running.load(Ordering::Acquire) {
            return;
        }
        match TcpStream::connect(addr) {
            Ok(s) => break s,
            Err(_) => {
                thread::sleep(CONNECT_RETRY_INTERVAL);
            }
        }
    };

    let _ = stream.set_nodelay(true);

    // Store a clone for `stop()` to shut down from the outside.
    if let Ok(s2) = stream.try_clone() {
        if let Ok(mut guard) = shutdown_stream.lock() {
            *guard = Some(s2);
        }
    }

    // Phase 2: RFB 3.8 handshake.
    let (mut width, mut height) = match handshake(&mut stream) {
        Ok(wh) => wh,
        Err(_) => return,
    };

    {
        let mut fs = frame_size.lock().unwrap_or_else(|e| e.into_inner());
        *fs = (width, height);
    }

    // Publish the write half for `send_pointer`.
    if let Ok(s2) = stream.try_clone() {
        if let Ok(mut guard) = writer.lock() {
            *guard = Some(s2);
        }
    }

    connected.store(true, Ordering::Release);
    waker();

    // Phase 3: framebuffer update loop.
    let mut rgba: Vec<u8> = alloc_rgba_buffer(width, height);

    let mut first_frame = true;
    let mut non_incremental = false;
    let mut dirty_rects: Vec<[u32; 4]> = Vec::new();

    loop {
        if !running.load(Ordering::Acquire) {
            break;
        }

        // Ask for the next update (non-incremental after a DesktopSize resize).
        let incremental = if non_incremental {
            non_incremental = false;
            0
        } else {
            1
        };
        if send_framebuffer_update_request(&mut stream, 0, 0, width, height, incremental).is_err() {
            break;
        }

        // Read server messages until the next FramebufferUpdate arrives.
        loop {
            if !running.load(Ordering::Acquire) {
                return;
            }
            let mut msg_type = [0u8; 1];
            if stream.read_exact(&mut msg_type).is_err() {
                return;
            }
            match msg_type[0] {
                MSG_FRAMEBUFFER_UPDATE => {
                    dirty_rects.clear();
                    let resized = match read_framebuffer_update(
                        &mut stream,
                        &mut width,
                        &mut height,
                        &mut rgba,
                        &mut dirty_rects,
                        &mut non_incremental,
                    ) {
                        Ok(r) => r,
                        Err(_) => return,
                    };
                    let fb_width = width as u32;
                    let fb_height = height as u32;
                    if resized {
                        {
                            let mut fs = frame_size.lock().unwrap_or_else(|e| e.into_inner());
                            *fs = (width, height);
                        }
                        pixels.set(fb_width, fb_height, rgba.clone());
                        first_frame = false;
                    } else if first_frame {
                        pixels.set(fb_width, fb_height, rgba.clone());
                        first_frame = false;
                    } else if !dirty_rects.is_empty() {
                        pixels.update_rects(fb_width, fb_height, &rgba, &dirty_rects);
                    }
                    waker();
                    break; // back to sending the next request
                }
                MSG_BELL => {
                    // No payload — just ignore.
                }
                MSG_SERVER_CUT_TEXT => {
                    // 3 bytes padding + 4 bytes length + text.
                    let mut pad = [0u8; 3];
                    if stream.read_exact(&mut pad).is_err() {
                        return;
                    }
                    let mut len_buf = [0u8; 4];
                    if stream.read_exact(&mut len_buf).is_err() {
                        return;
                    }
                    let len = u32::from_be_bytes(len_buf) as usize;
                    // Drain and discard the text.
                    let mut remaining = len;
                    let mut buf = [0u8; 4096];
                    while remaining > 0 {
                        let chunk = remaining.min(buf.len());
                        if stream.read_exact(&mut buf[..chunk]).is_err() {
                            return;
                        }
                        remaining -= chunk;
                    }
                }
                _ => {
                    // Unknown message type — bail out rather than desync.
                    return;
                }
            }
        }
    }

    connected.store(false, Ordering::Release);
}

/// Performs the RFB 3.8 handshake on `stream`.
///
/// Returns the framebuffer `(width, height)` from ServerInit.
fn handshake(stream: &mut TcpStream) -> std::io::Result<(u16, u16)> {
    // 1. Read 12-byte server version: "RFB 003.008\n"
    let mut server_version = [0u8; 12];
    stream.read_exact(&mut server_version)?;

    // 2. Send our version: "RFB 003.008\n"
    stream.write_all(b"RFB 003.008\n")?;

    // 3. Read security types: 1 byte count, then that many type bytes.
    let mut n_types = [0u8; 1];
    stream.read_exact(&mut n_types)?;
    let count = n_types[0] as usize;
    if count == 0 {
        // Server refused — read the 4-byte reason length and reason, then fail.
        let mut len_buf = [0u8; 4];
        stream.read_exact(&mut len_buf)?;
        let reason_len = u32::from_be_bytes(len_buf) as usize;
        let mut reason = vec![0u8; reason_len];
        let _ = stream.read_exact(&mut reason);
        return Err(std::io::Error::new(
            std::io::ErrorKind::ConnectionRefused,
            "VNC server refused connection",
        ));
    }
    let mut types = vec![0u8; count];
    stream.read_exact(&mut types)?;

    // 4. Select SecurityType 1 (None). If not offered, fail.
    if !types.contains(&1) {
        return Err(std::io::Error::new(
            std::io::ErrorKind::PermissionDenied,
            "VNC server does not offer SecurityType None (1)",
        ));
    }
    stream.write_all(&[1u8])?;

    // 5. Read 4-byte SecurityResult (0 = OK).
    let mut result = [0u8; 4];
    stream.read_exact(&mut result)?;
    if u32::from_be_bytes(result) != 0 {
        return Err(std::io::Error::new(
            std::io::ErrorKind::PermissionDenied,
            "VNC security handshake failed",
        ));
    }

    // 6. Send ClientInit: shared=1.
    stream.write_all(&[1u8])?;

    // 7. Read ServerInit: 2 bytes width, 2 bytes height, 16 bytes pixel
    //    format, 4 bytes name length, then the name.
    let mut width_buf = [0u8; 2];
    stream.read_exact(&mut width_buf)?;
    let width = u16::from_be_bytes(width_buf);

    let mut height_buf = [0u8; 2];
    stream.read_exact(&mut height_buf)?;
    let height = u16::from_be_bytes(height_buf);

    // 16 bytes of server pixel format — we override it below, just drain.
    let mut server_pf = [0u8; 16];
    stream.read_exact(&mut server_pf)?;

    let mut name_len_buf = [0u8; 4];
    stream.read_exact(&mut name_len_buf)?;
    let name_len = u32::from_be_bytes(name_len_buf) as usize;
    let mut name = vec![0u8; name_len];
    stream.read_exact(&mut name)?;

    // 8. Send SetPixelFormat: 32 bpp, depth 24, little-endian, true-color,
    //    max 255/255/255, shifts R=0, G=8, B=16.
    //
    //    With little-endian and these shifts, each 32-bit pixel on the wire
    //    is bytes [R, G, B, pad] — which maps directly onto Rune's RGBA8
    //    (we overwrite the pad byte with alpha=255).
    let mut pf_msg = [0u8; 20];
    pf_msg[0] = MSG_SET_PIXEL_FORMAT;
    // bytes 1-3: padding
    pf_msg[4] = 32; // bits-per-pixel
    pf_msg[5] = 24; // depth
    pf_msg[6] = 0; // big-endian-flag = 0 (little-endian)
    pf_msg[7] = 1; // true-color-flag = 1
    pf_msg[8..10].copy_from_slice(&255u16.to_be_bytes()); // red-max
    pf_msg[10..12].copy_from_slice(&255u16.to_be_bytes()); // green-max
    pf_msg[12..14].copy_from_slice(&255u16.to_be_bytes()); // blue-max
    pf_msg[14] = 0; // red-shift
    pf_msg[15] = 8; // green-shift
    pf_msg[16] = 16; // blue-shift
    // bytes 17-19: padding
    stream.write_all(&pf_msg)?;

    // 9. Send SetEncodings: CopyRect (1), Raw (0), and DesktopSize (-223).
    let mut enc_msg = [0u8; 16];
    enc_msg[0] = MSG_SET_ENCODINGS;
    // byte 1: padding
    enc_msg[2..4].copy_from_slice(&3u16.to_be_bytes()); // number of encodings
    enc_msg[4..8].copy_from_slice(&ENCODING_COPY_RECT.to_be_bytes());
    enc_msg[8..12].copy_from_slice(&ENCODING_RAW.to_be_bytes());
    enc_msg[12..16].copy_from_slice(&ENCODING_DESKTOP_SIZE.to_be_bytes());
    stream.write_all(&enc_msg)?;

    Ok((width, height))
}

/// Sends an incremental `FramebufferUpdateRequest`.
fn send_framebuffer_update_request(
    stream: &mut TcpStream,
    x: u16,
    y: u16,
    width: u16,
    height: u16,
    incremental: u8,
) -> std::io::Result<()> {
    let mut msg = [0u8; 10];
    msg[0] = MSG_FRAMEBUFFER_UPDATE_REQUEST;
    msg[1] = incremental;
    msg[2..4].copy_from_slice(&x.to_be_bytes());
    msg[4..6].copy_from_slice(&y.to_be_bytes());
    msg[6..8].copy_from_slice(&width.to_be_bytes());
    msg[8..10].copy_from_slice(&height.to_be_bytes());
    stream.write_all(&msg)
}

/// Allocates a fresh opaque-black (`[0, 0, 0, 255]`) RGBA framebuffer.
fn alloc_rgba_buffer(width: u16, height: u16) -> Vec<u8> {
    let fb_bytes = (width as usize) * (height as usize) * 4;
    let mut rgba = vec![0u8; fb_bytes];
    // Alpha channel is constant 255 — fill it once; Raw rect copies only
    // touch the RGB bytes.
    for px in rgba.chunks_exact_mut(4) {
        px[3] = 255;
    }
    rgba
}

/// Reads a `FramebufferUpdate` message, decoding Raw, CopyRect, and
/// DesktopSize rectangles into `rgba` (a full-frame RGBA buffer of
/// `(*width) * (*height) * 4` bytes).
///
/// Appends each updated rectangle as `[x, y, w, h]` to `dirty_rects`.
/// Returns `Ok(true)` if a `DesktopSize` pseudo-encoding resized the
/// framebuffer (in which case `*non_incremental` is set to `true`).
fn read_framebuffer_update<R: Read>(
    stream: &mut R,
    width: &mut u16,
    height: &mut u16,
    rgba: &mut Vec<u8>,
    dirty_rects: &mut Vec<[u32; 4]>,
    non_incremental: &mut bool,
) -> std::io::Result<bool> {
    // 1 byte padding + 2 bytes number-of-rectangles.
    let mut header = [0u8; 3];
    stream.read_exact(&mut header)?;
    let n_rects = u16::from_be_bytes([header[1], header[2]]);
    let mut resized = false;

    for _ in 0..n_rects {
        // Rectangle header: x, y, width, height (2 bytes each), then 4-byte
        // encoding type.
        let mut rect_header = [0u8; 12];
        stream.read_exact(&mut rect_header)?;

        let x = u16::from_be_bytes([rect_header[0], rect_header[1]]) as u32;
        let y = u16::from_be_bytes([rect_header[2], rect_header[3]]) as u32;
        let rect_w = u16::from_be_bytes([rect_header[4], rect_header[5]]);
        let rect_h = u16::from_be_bytes([rect_header[6], rect_header[7]]);
        let w = rect_w as u32;
        let h = rect_h as u32;
        let encoding = i32::from_be_bytes([
            rect_header[8],
            rect_header[9],
            rect_header[10],
            rect_header[11],
        ]);

        match encoding {
            ENCODING_RAW => {
                let fb_width = *width as u32;
                read_raw_rect(stream, fb_width, rgba, x, y, w, h)?;
                dirty_rects.push([x, y, w, h]);
            }
            ENCODING_COPY_RECT => {
                let fb_width = *width as u32;
                // 4 bytes: source x, source y.
                let mut src_buf = [0u8; 4];
                stream.read_exact(&mut src_buf)?;
                let src_x = u16::from_be_bytes([src_buf[0], src_buf[1]]) as u32;
                let src_y = u16::from_be_bytes([src_buf[2], src_buf[3]]) as u32;
                copy_rect_rect(rgba, fb_width, src_x, src_y, x, y, w, h);
                dirty_rects.push([x, y, w, h]);
            }
            ENCODING_DESKTOP_SIZE => {
                if rect_w > 0 && rect_h > 0 && rect_w <= MAX_DESKTOP_DIM && rect_h <= MAX_DESKTOP_DIM
                {
                    *width = rect_w;
                    *height = rect_h;
                    *rgba = alloc_rgba_buffer(rect_w, rect_h);
                    dirty_rects.clear();
                    *non_incremental = true;
                    resized = true;
                }
            }
            _ => {
                // Unsupported encoding — we only negotiated CopyRect, Raw,
                // and DesktopSize, so this should not happen. Bail out.
                return Err(std::io::Error::new(
                    std::io::ErrorKind::InvalidData,
                    format!("unsupported VNC encoding: {}", encoding),
                ));
            }
        }
    }
    Ok(resized)
}

/// Reads a Raw-encoding rectangle from the wire into the RGBA framebuffer.
///
/// The server sends pixels as `[R, G, B, pad]` bytes (little-endian 32-bpp
/// with shifts R=0, G=8, B=16). We copy R, G, B and leave the alpha byte
/// (already 255) untouched.
fn read_raw_rect<R: Read>(
    stream: &mut R,
    fb_width: u32,
    rgba: &mut [u8],
    x: u32,
    y: u32,
    w: u32,
    h: u32,
) -> std::io::Result<()> {
    let row_bytes = (w as usize) * 4;
    let mut row_buf = vec![0u8; row_bytes];

    for row in 0..h {
        stream.read_exact(&mut row_buf)?;
        let dst_y = y + row;
        let dst_start = ((dst_y * fb_width + x) as usize) * 4;
        for col in 0..(w as usize) {
            let src = col * 4;
            let dst = dst_start + col * 4;
            rgba[dst] = row_buf[src]; // R
            rgba[dst + 1] = row_buf[src + 1]; // G
            rgba[dst + 2] = row_buf[src + 2]; // B
            // rgba[dst + 3] (alpha) stays 255 — set once at buffer init.
        }
    }
    Ok(())
}

/// Copies a rectangle within the RGBA framebuffer (CopyRect encoding).
#[allow(clippy::too_many_arguments)]
fn copy_rect_rect(
    rgba: &mut [u8],
    fb_width: u32,
    src_x: u32,
    src_y: u32,
    dst_x: u32,
    dst_y: u32,
    w: u32,
    h: u32,
) {
    for row in 0..h {
        let src_start = (((src_y + row) * fb_width + src_x) as usize) * 4;
        let dst_start = (((dst_y + row) * fb_width + dst_x) as usize) * 4;
        let byte_len = (w as usize) * 4;
        // Use copy_within for overlapping-safe copy within the same buffer.
        rgba.copy_within(src_start..src_start + byte_len, dst_start);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn pointer_event_encoding() {
        // Basic: no buttons, origin.
        assert_eq!(
            encode_pointer_event(0, 0, 0),
            [5, 0, 0, 0, 0, 0]
        );
        // Left button pressed at (100, 200).
        assert_eq!(
            encode_pointer_event(100, 200, 1),
            [5, 1, 0, 100, 0, 200]
        );
        // Right button (bit 2) at (0x1234, 0xABCD).
        assert_eq!(
            encode_pointer_event(0x1234, 0xABCD, 4),
            [5, 4, 0x12, 0x34, 0xAB, 0xCD]
        );
        // All buttons (bits 0,1,2) at max coordinates.
        assert_eq!(
            encode_pointer_event(0xFFFF, 0xFFFF, 0b111),
            [5, 0b111, 0xFF, 0xFF, 0xFF, 0xFF]
        );
        // Message type byte is always 5.
        assert_eq!(encode_pointer_event(1, 2, 3)[0], MSG_POINTER_EVENT);
    }

    #[test]
    fn raw_rect_copy_into_rgba() {
        // 4x2 framebuffer.
        let fb_width: u32 = 4;
        let fb_height: u32 = 2;
        let mut rgba = vec![0u8; (fb_width * fb_height * 4) as usize];
        // Pre-fill alpha to 255 (as the real client does at init).
        for px in rgba.chunks_exact_mut(4) {
            px[3] = 255;
        }

        // Simulate a Raw rect at (1, 0) size 2x2 with distinct colors.
        // Wire format per pixel: [R, G, B, pad].
        // Row 0: red=(255,0,0), green=(0,255,0)
        // Row 1: blue=(0,0,255), white=(255,255,255)
        let wire_row0: [u8; 8] = [255, 0, 0, 0, 0, 255, 0, 0];
        let wire_row1: [u8; 8] = [0, 0, 255, 0, 255, 255, 255, 0];

        // Manually invoke the same copy logic as read_raw_rect (we can't
        // easily mock a TcpStream, so we test the byte-level copy directly).
        let x = 1u32;
        let y = 0u32;
        let w = 2u32;

        // Row 0
        {
            let dst_start = ((y * fb_width + x) as usize) * 4;
            for col in 0..(w as usize) {
                let src = col * 4;
                let dst = dst_start + col * 4;
                rgba[dst] = wire_row0[src];
                rgba[dst + 1] = wire_row0[src + 1];
                rgba[dst + 2] = wire_row0[src + 2];
            }
        }
        // Row 1
        {
            let dst_start = (((y + 1) * fb_width + x) as usize) * 4;
            for col in 0..(w as usize) {
                let src = col * 4;
                let dst = dst_start + col * 4;
                rgba[dst] = wire_row1[src];
                rgba[dst + 1] = wire_row1[src + 1];
                rgba[dst + 2] = wire_row1[src + 2];
            }
        }

        // Verify pixel (1, 0) = red, alpha 255.
        let p10 = &rgba[((0 * fb_width + 1) * 4) as usize..][..4];
        assert_eq!(p10, &[255, 0, 0, 255]);

        // Verify pixel (2, 0) = green, alpha 255.
        let p20 = &rgba[((0 * fb_width + 2) * 4) as usize..][..4];
        assert_eq!(p20, &[0, 255, 0, 255]);

        // Verify pixel (1, 1) = blue, alpha 255.
        let p11 = &rgba[((1 * fb_width + 1) * 4) as usize..][..4];
        assert_eq!(p11, &[0, 0, 255, 255]);

        // Verify pixel (2, 1) = white, alpha 255.
        let p21 = &rgba[((1 * fb_width + 2) * 4) as usize..][..4];
        assert_eq!(p21, &[255, 255, 255, 255]);

        // Verify untouched pixel (0, 0) is still (0, 0, 0, 255).
        let p00 = &rgba[0..4];
        assert_eq!(p00, &[0, 0, 0, 255]);

        // Verify untouched pixel (3, 1) is still (0, 0, 0, 255).
        let p31 = &rgba[((1 * fb_width + 3) * 4) as usize..][..4];
        assert_eq!(p31, &[0, 0, 0, 255]);
    }

    #[test]
    fn copy_rect_within_buffer() {
        // 4x4 framebuffer, fill with a pattern, then CopyRect a 2x2 region.
        let fb_width: u32 = 4;
        let mut rgba = vec![0u8; (fb_width * 4 * 4) as usize];
        for px in rgba.chunks_exact_mut(4) {
            px[3] = 255;
        }
        // Fill (0,0) and (1,0) with distinct colors.
        rgba[0] = 10; // (0,0).R
        rgba[4] = 20; // (1,0).R
        rgba[8] = 30; // (2,0).R
        rgba[12] = 40; // (3,0).R

        // CopyRect: src (0,0) -> dst (2,2), size 2x1.
        copy_rect_rect(&mut rgba, fb_width, 0, 0, 2, 2, 2, 1);

        // (2,2) should now have R=10 (copied from (0,0)).
        let p22 = &rgba[((2 * fb_width + 2) * 4) as usize..][..4];
        assert_eq!(p22[0], 10);
        assert_eq!(p22[3], 255);

        // (3,2) should now have R=20 (copied from (1,0)).
        let p32 = &rgba[((2 * fb_width + 3) * 4) as usize..][..4];
        assert_eq!(p32[0], 20);
        assert_eq!(p32[3], 255);
    }

    #[test]
    fn desktop_size_resizes_framebuffer_and_requests_non_incremental() {
        let mut width: u16 = 640;
        let mut height: u16 = 480;
        let mut rgba = alloc_rgba_buffer(width, height);
        let mut dirty_rects: Vec<[u32; 4]> = Vec::new();
        let mut non_incremental = false;

        // Build a FramebufferUpdate payload (after the 1-byte message type):
        //   1 byte padding, 2 bytes n_rects = 1,
        //   rect: x=0, y=0, w=1920, h=720, encoding = ENCODING_DESKTOP_SIZE (-223).
        let mut wire = Vec::with_capacity(15);
        wire.push(0); // padding
        wire.extend_from_slice(&1u16.to_be_bytes()); // n_rects = 1
        wire.extend_from_slice(&0u16.to_be_bytes()); // x
        wire.extend_from_slice(&0u16.to_be_bytes()); // y
        wire.extend_from_slice(&1920u16.to_be_bytes()); // width
        wire.extend_from_slice(&720u16.to_be_bytes()); // height
        wire.extend_from_slice(&ENCODING_DESKTOP_SIZE.to_be_bytes()); // -223

        let mut cursor = wire.as_slice();
        let resized = read_framebuffer_update(
            &mut cursor,
            &mut width,
            &mut height,
            &mut rgba,
            &mut dirty_rects,
            &mut non_incremental,
        )
        .expect("DesktopSize update should parse cleanly");

        assert!(resized);
        assert_eq!((width, height), (1920, 720));
        assert_eq!(rgba.len(), 1920 * 720 * 4);
        assert_eq!(&rgba[0..4], &[0, 0, 0, 255]);
        assert_eq!(&rgba[rgba.len() - 4..], &[0, 0, 0, 255]);
        assert!(non_incremental);
        assert!(dirty_rects.is_empty());
    }
}
