"""Shared release colour curve, typeface selection and media probing."""
import json
import os
import subprocess
from pathlib import Path

from PIL import ImageFont

GRADE = "scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=gbrp16le,curves=interp=pchip:master='0/0.003 0.12/0.112 0.32/0.296 0.54/0.537 0.73/0.765 0.91/0.933 1/0.994':r='0/0 0.25/0.243 0.5/0.5 0.77/0.775 1/1':b='0/0.004 0.24/0.247 0.55/0.55 0.82/0.814 1/0.996',scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p,setparams=range=limited:color_primaries=bt709:colorspace=bt709:color_trc=bt709"


def font(size, serif=False):
    configured=os.environ.get('FORTH_TITLE_FONT' if serif else 'FORTH_LABEL_FONT')
    names=([configured] if configured else [])+(
        ['/System/Library/Fonts/Supplemental/Baskerville.ttc','/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf']
        if serif else ['/System/Library/Fonts/Avenir Next.ttc','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'])
    return ImageFont.truetype(str(next(Path(n) for n in names if Path(n).exists())),size)


def probe(path):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))
