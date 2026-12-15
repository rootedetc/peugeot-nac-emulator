import sys,pathlib,threading,time
sys.path.insert(0,'tools')
import native_p0_witness as w
d=pathlib.Path(__file__).parent
log=open(d/'pan.log','w',buffering=1)
lock=threading.RLock()
old=w.Qmp
class P(old):
 def __init__(self,*a):
  super().__init__(*a)
  threading.Thread(target=self.sample,daemon=True).start()
 def cmd(self,obj):
  with lock:return super().cmd(obj)
 def reg(self,tag):
  r=self.cmd({'execute':'human-monitor-command','arguments':{'command-line':'xp /5wx 0x02400040'}})
  print(time.time(),(d/'witness/console.log').stat().st_size,tag,repr(r),file=log)
 def sample(self):
  while True:
   try:self.reg('poll')
   except Exception as e:
    print(repr(e),file=log);return
   time.sleep(.10)
 def screendump(self,p):
  with lock:
   self.reg('before-'+p.name)
   r=super().screendump(p)
   self.reg('after-'+p.name)
   return r
w.Qmp=P
w.DIAG_POLL_S=3
sys.exit(w.main())
