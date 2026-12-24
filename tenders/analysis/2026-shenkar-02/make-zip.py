"""חבילת ZIP של תיקיית הניתוח – בשיטה התואמת Windows.

שמות הקבצים נשמרים בקידוד cp862 (עברית DOS – הקידוד שבו "תיקייה דחוסה" של Windows
קוראת שמות בלי דגל UTF-8), ובנוסף בשדה Info-ZIP Unicode Path (0x7075) ב-UTF-8,
כך ש-7-Zip, WinRAR, macOS ולינוקס מציגים את השמות נכון גם הם.
שמות עם תווים שאין להם ייצוג ב-cp862 (למשל "–" או מירכאות) – נעצרים עם שגיאה.

הרצה (מתוך התיקייה): python3 make-zip.py <out.zip> [קבצים / תיקיות...]
ברירת מחדל: כל קובצי docx / xlsx / md בתיקייה ובתת-התיקיות (בלי סקריפטים).
"""
import os
import struct
import sys
import zipfile
import zlib

ENC = 'cp862'


class WinZipInfo(zipfile.ZipInfo):
    def _encodeFilenameFlags(self):
        return self.filename.encode(ENC), self.flag_bits & ~0x800


def add(zf, path, arc):
    raw = arc.encode(ENC)  # שגיאה = שם לא תואם Windows
    zi = WinZipInfo(arc, date_time=(2026, 12, 24, 12, 0, 0))
    zi.compress_type = zipfile.ZIP_DEFLATED
    zi.create_system = 0  # MS-DOS
    uni = arc.encode('utf-8')
    zi.extra = struct.pack('<HHBI', 0x7075, 5 + len(uni), 1, zlib.crc32(raw)) + uni
    with open(path, 'rb') as f:
        zf.writestr(zi, f.read())


def main():
    out, *items = sys.argv[1:]
    if not items:
        items = ['.']
    files = []
    for it in items:
        if os.path.isdir(it):
            for root, _, names in os.walk(it):
                for n in sorted(names):
                    if n.endswith(('.docx', '.xlsx', '.md')):
                        files.append(os.path.normpath(os.path.join(root, n)))
        else:
            files.append(os.path.normpath(it))
    files = sorted(set(files))
    with zipfile.ZipFile(out, 'w') as zf:
        for f in files:
            add(zf, f, f.replace(os.sep, '/'))
    print('written', out, len(files), 'files')


if __name__ == '__main__':
    main()
