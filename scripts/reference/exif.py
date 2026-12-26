"""exif.py - prints focal length, aperture and exposure of every photo"""
import pathlib; HOME=pathlib.Path(__file__).resolve().parents[2].as_posix()          # the project folder; intermediate files go to work/, the free panorama is at polyhaven.com/a/small_hangar_01
from PIL import Image, ExifTags
import glob,os
src=(HOME+'/photo_reference')
seen=set()
for f in sorted(glob.glob(src+'/*.jpeg')):
    im=Image.open(f); e=im.getexif(); s=e.get_ifd(0x8769)
    t={ExifTags.TAGS.get(k,k):v for k,v in s.items()}
    fl=t.get('FocalLength'); f35=t.get('FocalLengthIn35mmFilm'); W,H=im.size
    print(os.path.basename(f)[:-5],(W,H),'model',e.get(272),'| f',float(fl) if fl else None,'f35',f35,'| N',float(t['FNumber']) if 'FNumber' in t else None,'| exp',float(t['ExposureTime']) if 'ExposureTime' in t else None,'ISO',t.get('ISOSpeedRatings'),'zoom',float(t['DigitalZoomRatio']) if 'DigitalZoomRatio' in t else None, 'icc', bool(im.info.get('icc_profile')))
