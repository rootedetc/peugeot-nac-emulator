/* nac_profile_provider.h — single source of truth for the guest-side
 * INKEServiceHolder<IActiveUserProfileManager> provider.
 *
 * What this is
 *   The shipped genkit config publishes `ActiveUserProfileManager` as a
 *   navkit reflection service (the name literal is in libNavKit.NDS.so).
 *   NavigationApp then resolves INavKit/UserProfile/IActiveUserProfileManager;
 *   its stub lives in the shipped library.  When that stub cannot reach a
 *   provider it serves its observer call by throwing
 *   _ZNK10QIODevice4readEv (std::__throw_bad_function_call): the engine was
 *   built without exception tables, so it never unwinds and dies in that throw
 *   on the same site.  Every NavigationApp death recorded so far carried that
 *   stderr line (evidence/nav-rct-5 console-final.log:765-766).
 *
 *   This provider puts back only the one protocol answer the stub needs —
 *   that a profile is active — so the engine proceeds to the shipped NDS
 *   diagnostics instead of dying in an uncaught throw.  It never paints, it
 *   never edits a shipped byte, and nothing else in the nav stack talks to it.
 *
 * Protocol (all on ONE UNIX stream socket, see nac_profile_provider.c)
 *   Every request and reply is a ';'-separated ASCII field list.
 *
 *     getActiveProfile;<client>;
 *         -> 1;active;<id>;<profile-name>;
 *         -> 0;inactive;;
 *
 *     getProfiles;<client>;
 *         -> 2;;<id>,<name>,<active>;<id>,<name>,<active>;...
 *         -> 2;;
 *
 *   <id> is a decimal uint32; <profile-name> is ASCII, no ';' or ','.  The
 *   reply is on the SAME connection (request/reply, one exchange per
 *   connection), so an unknown request is answered but distinguishable:
 *
 *     unknown;<request-name>;
 *
 *   Correctness rule this lane holds itself to: this file is the ONLY place
 *   the protocol is defined.  The C provider and tools/nav_profile_provider.py
 *   (the gate preflight) both read the literals here, so a change to one side
 *   cannot silently diverge from the other (tests/test_nav_profile_provider.py).
 *
 * Status vs the real interface: this is a *provider behind the shipped stub*,
 * chosen over a vtable stub injected into INKEServiceHolder because the
 * interface's vtable layout that the notes quote does not reproduce: the words
 * at IActiveUserProfileManager's vtable (0x3a4446c8) are a typeinfo pointer
 * followed by boost Trip-service typeinfo pointers, not callees, so a stub
 * would blind-call through non-code addresses.  Registering through the shipped
 * reflection protocol cannot corrupt the engine, and a wrong protocol answer is
 * observable as a wrong answer (never as a fake success).
 *
 * Layout one more level down: ActiveUserProfileManager is published by the
 * navkit *reflection* service, so its consumer resolves it over the same
 * reflection transport.  The provider therefore lives on a UDS whose path is
 * set by NAC_PROFILE_PROVIDER_SOCK; the guard/verification lane supplies the
 * consumer-side observation, and until that matches, this provider stays OFF by
 * default (service hook NAC_RT_PROFILE_PROVIDER=1).
 */
#ifndef NAC_PROFILE_PROVIDER_H
#define NAC_PROFILE_PROVIDER_H

/* Service identity, exactly the shipped reflection name. */
#define NAC_PROFILE_PROVIDER_SERVICE "ActiveUserProfileManager"
#define NAC_PROFILE_PROVIDER_CLIENT_REGEX "IActiveUserProfileManager"

/* Default endpoint (AF_UNIX, SOCK_STREAM).
 *
 * NOT proven.  The shipped navkit.service sets
 *   NAVKIT_REFLECTION_PORT=uds:///run/navkit;3000
 * and GenKit (which has no reflection setting of its own) Requires/After
 * navkit.service, so /run/navkit is the documented reflection endpoint and
 * NavKitApp is its server.  The provider therefore listens on a path *under*
 * that documented directory rather than beside it.  Whether the reflection
 * transport addresses a service by one socket (:3000) with a component header
 * or by a per-component path is NOT established by the files read so far, so
 * the run overrides this with NAC_RT_PROFILE_PROVIDER_SOCK and the guest dump
 * reports `ss -lx` plus the provider log to settle it. */
#define NAC_PROFILE_PROVIDER_DEFAULT_SOCK "/run/navkit/activeuserprofilemanager"

/* Fixture the provider serves.  Deterministic so the witness can assert it. */
#define NAC_PROFILE_PROVIDER_CLIENT "1"
#define NAC_PROFILE_PROVIDER_ID "1"
#define NAC_PROFILE_PROVIDER_NAME "default"
#define NAC_PROFILE_PROVIDER_ACTIVE "1"

/* Request names. */
#define NAC_PROFILE_REQ_ACTIVE "getActiveProfile"
#define NAC_PROFILE_REQ_PROFILES "getProfiles"

/* Reply status words. */
#define NAC_PROFILE_R_STATUS "1"       /* known request, answered             */
#define NAC_PROFILE_R_UNKNOWN "unknown" /* unknown request name               */
#define NAC_PROFILE_R_ACTIVE "1"       /* profile is active                   */
#define NAC_PROFILE_R_INACTIVE "0"

/* Runtime markers (grep-able contract; the witness asserts them verbatim). */
#define NAC_PROFILE_MARK_READY "NAC_PROFILE_PROVIDER_READY"
#define NAC_PROFILE_MARK_REQUEST "NAC_PROFILE_PROVIDER_REQUEST"
#define NAC_PROFILE_MARK_REPLY "NAC_PROFILE_PROVIDER_REPLY"
#define NAC_PROFILE_MARK_ERROR "NAC_PROFILE_PROVIDER_ERROR"
#define NAC_PROFILE_MARK_BUSY "NAC_PROFILE_PROVIDER_SOCK_BUSY"

#endif /* NAC_PROFILE_PROVIDER_H */
