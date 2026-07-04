import micropython
import mip
import inspect
import uasyncio
import pathlib
import uaiohttpclient
import sys
import os

# mip.install("inspect")
# mip.install("uaiohttpclient")
# mip.install("logging")
# mip.install("github:dhrosa/udataclasses/", mpy=True)

# import sys
# import os
#
# import micropython
# import mip
#
# import httplib2
# import uaiohttpclient
#
# print(mip.opt_level())
# print(micropython.const(x=123))
# print(dir(mip), dir(micropython))
# mip.add_library()
#
# micropython.add_library()
print("###")
print(os.listdir(""))
print(os.listdir("/lib/"))
print(sys.modules)
print(sys.__dict__)
print(mip.const)
print(mip.__dict__)
print(micropython.__dict__)

print("$$$$")
_path = sys.path
print("path", _path)
sys.path = ()
try:
    print(dir(sys))
    print(dir(sys.__dict__))
    print(help("modules"))
    print(dir(uaiohttpclient))
    print(sys.path)
finally:
    print(sys.path)
    print("In final part")
    sys.path = _path
    del _path


def extra_method():
    pass
