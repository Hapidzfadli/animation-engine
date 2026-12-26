from dasar import *
import addon_utils,shutil,zipfile
def mpfb():
    d=bpy.utils.user_resource('EXTENSIONS',path='user_default/mpfb',create=True)
    if not os.path.exists(d+'/__init__.py'): zipfile.ZipFile(R+'mpfb.zip').extractall(d)
    bpy.context.preferences.extensions.repos
    addon_utils.enable('bl_ext.user_default.mpfb',default_set=True)
    import importlib
    L=importlib.import_module('bl_ext.user_default.mpfb.services.locationservice').LocationService
    u=L.get_user_data(); os.makedirs(u,exist_ok=True)
    if not os.path.exists(u+'/skins'): zipfile.ZipFile(R+'mhsys.zip').extractall(u)
    print('DATA',u,os.listdir(u))
    g=lambda n,c:getattr(importlib.import_module('bl_ext.user_default.mpfb.services.'+n),c)
    return g('humanservice','HumanService'),g('targetservice','TargetService'),u
