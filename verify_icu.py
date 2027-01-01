"""Optional independent check on Linux with ICU 76. No network."""
import ctypes as c
def categories(tag,kind):
    lib=c.CDLL('libicui18n.so.76')
    ptr=c.c_void_p
    def fn(name,out,*args):
        f=getattr(lib,name+'_76')
        f.restype=out
        f.argtypes=args
        return f
    err=c.c_int(0)
    def call(f,*args):
        result=f(*args,c.byref(err))
        if err.value>0: raise RuntimeError(err.value)
        return result
    p=call(fn('uplrules_openForType',ptr,c.c_char_p,c.c_int,ptr),tag.encode(),kind)
    e=call(fn('uplrules_getKeywords',ptr,ptr,ptr),p)
    nxt=fn('uenum_next',c.c_char_p,ptr,ptr,ptr)
    out=[]
    while (s:=call(nxt,e,None)):
        out.append(s.decode())
    fn('uenum_close',None,ptr)(e)
    fn('uplrules_close',None,ptr)(p)
    return sorted(out)

if __name__=='__main__':
    for tag in ['root','ba','tt','tg','ru','ko','en']:
        print(tag, categories(tag,0),categories(tag,1))
