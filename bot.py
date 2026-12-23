import asyncio

try:
    loop = asyncio.get_event_loop()
except RuntimeError:
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

from pyrogram.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    CallbackQuery,
    ForceReply,
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardRemove,
    BotCommand,
    InputMediaDocument,
)
from pyrogram import Client, filters, StopTransmission, idle
from pyrogram.errors import FloodWait
from pyrogram.enums import MessageEntityType

from functools import reduce
import os
import re
import random
import threading
import time
import subprocess
import shutil
import img2pdf
import json
import requests
import edge_tts
import cv2
import gc

from pypdf import PdfWriter, PdfReader
from PIL import Image
import pypdfium2 as pdfium
from textwrap import wrap
from pdfCropMargins import crop
from math import ceil

import ebooklib
from ebooklib import epub
from bs4 import BeautifulSoup

import internetarchive as ia
from googletrans import Translator

from google import genai
from google.genai import types

import static_ffmpeg
static_ffmpeg.add_paths()

try:
    import audioread
except ImportError:
    audioread = None

from Mongo_Class import *

MUB_Db = Mongo_Db("Telegram_Db", "MUB")

Blur_Dict, callback_dict, Callback_D, Merge_Quee, VChange = {}, {}, {}, {}, {}


def Check_Gtoken(api_key):
    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
    try:
        response = requests.get(url, timeout=10)
        return response.status_code == 200
    except Exception:
        return False


def Filter_Apis(Gemini_Tokens):
    Apis = []
    tokens = [t.strip() for t in Gemini_Tokens.strip().split() if t.strip()]
    for Api in tokens:
        if Check_Gtoken(Api):
            Apis.append(Api)
    return Apis


def run_cmd(cmd_args, check=False):
    """Run a command safely without shell injection issues."""
    return subprocess.run(cmd_args, check=check)


####### Config #######

Bot_Token = os.environ['Bot_Token']
Api_Id = os.environ['Api_Id']
Api_Hash = os.environ['Api_Hash']
Serv_Acc = os.environ['Service_Acc']
access_key = os.environ['access_key']
secret_key = os.environ['secret_key']
admins = os.environ['admins']
Gemini_Tokens = os.environ['Gemini_Tokens']
Apis = Filter_Apis(Gemini_Tokens)
Admins = [a.strip() for a in admins.split(',') if a.strip()]

Public_Loop = False


def Pyrogram_Client(Bot_Token):
    Bot_Identifier = Bot_Token.split(':')[0]
    Session_file = Bot_Identifier + '_session_prm_bot'
    bot = Client(
        Session_file,
        api_id=Api_Id,
        api_hash=Api_Hash,
        bot_token=Bot_Token,
        in_memory=False,
    )
    return bot, Bot_Identifier


bot, Bot_Identifier = Pyrogram_Client(Bot_Token)


#### Bot Constants & Options ####

Photo_Blur_buttons = [['11', '11'], ['31', '31'], ['109 ', '109 '], ['185 ', '185 '], ['261 ', '261 '], ['491 ', '491 ']]
Amplify_Buttons = [['05db', '05'], ['10db', '10'], ['15db', '15'], ['20db', '20'], ['25db', '25']]
Aud_Comp_Buttons = [['10k', '10'], ['20k', '20'], ['30k', '30'], ['40k', '40'], ['50k', '50']]
Speed_Buttons = [['x1.25', '1.25'], ['x1.5', '1.5'], ['x1.75', '1.75'], ['x2', '2']]
Slow_Buttons = [['x0.75', '0.75'], ['x0.5', '0.5']]
Vid_Cov_Ops = [['To Mp3', '2mp3'], ['To Mp4', '2mp4']]

Premium_Opts = [['رفع لأرشيف', 'ToArch']]
Compress_Op = [['ضغط', 'Compress']]
Other_Opts = [['Zip', 'Zip']]
Other_Options = [['تسمية', 'Renm'], ['تفاصيل', 'Det']] + Other_Opts
Photo_Audio_Ops = [['منتجة', 'Montaj']]
T_linebreak = '\n\n ◾ــــــــــــــ◾ \n\n'
Tr_linebreak = '\n\n 🟡ــــــــــــــــــــــــــــــ🟡 \n\n'

Ex_Opt = [['استخراج', 'Ex']]
Translate_Opts = [['ترجمة', 'Trans']]
Cbx_Option = Ex_Opt + Other_Options + Translate_Opts
Photo_Options = [['دمج', 'IMerge'], ['Ocr', 'Ocr']] + Photo_Audio_Ops + Other_Opts + Translate_Opts
Photo_Multi_Options = ['IMerge', 'PMake']
Gemini_Model_Op = [['Gemini Ai', 'Gemini']]
LANGS_Modules = [['Google Translate', 'GTrans']]
g_langs = [
    'العربية | ar', 'الإنجليزية | en', 'الفرنسية | fr', 'الألمانية | de', 'العبرية iw  |  iw',
    'العبرية he | he', 'اليونانية | el', 'الأمهرية | am', 'الباسك | eu', 'البنغالية | bn',
    'البرتغالية  | pt', 'البلغارية | bg', 'الكتالانية | ca', 'الشيروكية | chr', 'الكرواتية | hr',
    'التشيكية | cs', 'الدنماركية | da', 'الهولندية | nl', 'الإستونية | et', 'الفلبينية | fil',
    'الفنلندية | fi', 'الغوجاراتية | gu', 'الهندية |  hi', 'المجرية | hu', 'الأيسلندية | is ',
    'الإندونيسية | id', 'الإيطالية | it', 'اليابانية | ja', 'الكانادا  | kn', 'الكورية | ko',
    'اللاتفية | lv', 'الليتوانية | lt', 'الماليزية |  ms', 'المالايالامية | ml', 'الماراثية |  mr',
    'النرويجية | no', 'البولندية | pl', 'الرومانية | ro', 'الروسية | ru', 'الصربية | sr',
    'الصينية  | zh-cn', 'الصينية TW | zh-tw', 'السلوفاكية | sk', 'السلوفينية | sl', 'الإسبانية | es',
    'السواحيلية | sw', 'السويدية | sv', 'التاميلية | ta', 'التيلوغوية | te', 'التايلاندية | th',
    'التركية|  tr', 'الأوردية | ur', 'الأوكرانية | uk', 'الفيتنامية | vi', 'الويلزية | cy',
    'الأفريكانية | af', 'الأرمينية | hy', 'الألبانية | sq', 'الأذريبيجانية | az', 'البيلاروسية | be',
    'البوسنية | bs', 'السبيونوية | ceb', 'الشيشوانية | ny', 'الكورسيكية | co', 'الهولندية | nl',
    'الاسبرانتو | eo', 'الاستوانية | et', 'الفلبينية | tl', 'الزولو | zu ', 'يوروبا | yo',
    'اليديشية | yi', 'xhosa | xh', 'الأوزبكية | uz ', 'أويغور | ug', 'طاجيكية | tg',
    'السودانية | su', 'الصومالية | so', 'السنهالية | si', 'السندية | sd', 'شونا | sn',
    'سيسوتو | st', 'الغيلية | gd', 'ساموا | sm', 'رومانية | ro', 'بنجابية | pa',
    'فارسية | fa', 'باشتو | ps', 'أوديا | or', 'نرويجية | no', 'نيبالية | ne',
    'ميانمارية | my', 'منغولية | mn', 'ماورية | mi', 'مالطية | mt', 'قيرغيزستانية | ky',
    'كردية | ku', 'الخميرية | km', 'الكازخستانية | kk', 'الجاوية | jw', 'الأيرلندية | ga',
    'الإندونيسية | id', 'الإيغبو | ig', 'المجرية | hu', 'همونغ | hmn', 'هاواي | haw',
    'هاوسا | ha', 'الكريولية | ht', 'الجورجية | ka', 'الجاليكية | gl', 'الفريزية | fy',
    'لاوية | lo', 'لاتينية | la', 'ليتوانية | lt', 'لوكسمبورغية | lb', 'المقدونية | mk',
    'الملغاشية | mg',
]

Ex_Pdf_Limit = 500
Ocr_Pdf_Limit = 100
Trim_Op = [['قص', 'Trim']]
Epub_Opts = Cbx_Option

# Media options extracted from P_MUB (excluding video Compress, keeping audio Compress)
Media_Options = [
    ['تضخيم', 'Amplify'],
    ['تسريع', 'Speeden'],
    ['تبطيئ', 'Slowen'],
    ['تحويل', 'Convert'],
    ['تغيير الصوت', 'Change'],
] + Trim_Op + Other_Options

Video_Options = Media_Options + [
    ['دمج', 'VMerge'],
    ['بلور', 'Blur'],
    ['Crop', 'Crop'],
    ['إبدال الصوت', 'SubAud'],
]

Audio_Options = Media_Options + Compress_Op + Photo_Audio_Ops + [
    ['دمج', 'AMerge'],
    ['تخط الصمت', 'Silence'],
    ['تقطيع', 'Frag'],
]

Renm_msg = "الآن أدخل الاسم الجديد "
To_Pdf_Opt = [['Conv to Pdf ', '2Pdf']]
Pdf_Options = [['دمج', 'PMerge'], ['Ocr', 'Ocr'], ['فك قفل طباعة', 'Unlock'], ['بلا حواشي', 'Marg']] + Trim_Op + Cbx_Option + Compress_Op
Pdf_Txt_Option = Other_Options + Trim_Op + Translate_Opts + [['دمج', 'TMerge']]
Pdf_Image_Option = [['صنع بدف', 'PMake']]
Pdf_Multi_Options = ['PMerge']
Pdf_Refunc_Methods = ['Renm', 'Trim']
Pdf_Trim_Msg = """
🛑 الآن أرسل نقطة البداية والنهاية بهذه الصورة 
 start-end 

 ♦️ يمكنك إرسال أكتر من مدى 

 مثال | 1-5 7 8 13-16
"""

Txt_Trim_Msg = """
🛑 الآن أرسل جملة البداية والنهاية بهذه الصورة 
 start ~ end 
"""

Media_Trim_Msg = """الآن أرسل نقطة البداية والنهاية بهذه الصورة

hh:mm:ss-hh:mm:ss

♦️ يمكنك إرسال أكتر من مدى 

 مثال | hh:mm:ss-hh:mm:ss hh:mm:ss-hh:mm:ss hh:mm:ss-hh:mm:ss
"""

Audio_Forms = (".mp3", ".ogg", ".m4a", ".aac", ".flac", ".wav", ".wma", ".opus", ".3gpp")
Video_Forms = (".mp4", ".mkv", ".mov", ".avi", ".wmv", ".avchd", ".webm", ".flv")
Image_forms = (".jpg", ".jpeg", ".png", ".tif", ".webp")

Gemini_Model = 'gemini-2.5-flash-lite'


### Helper Functions ###

def replace_ext(file_path, new_suffix):
    """Safely replace only the final file extension."""
    base, _ = os.path.splitext(file_path)
    return base + new_suffix


async def tts_ai(text, VOICE):
    Res = f'{VOICE}.mp3'
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(Res)
    return Res


### Media Functions (bot.py + P_MUB.py) ###

def Vid_Mk(Vid, Aud):
    Vid_Res = replace_ext(Vid, '_Merged.mp4')
    run_cmd([
        'ffmpeg', '-i', Vid, '-i', Aud,
        '-c:v', 'copy', '-c:a', 'aac',
        '-map', '0:v:0', '-map', '1:a:0',
        Vid_Res, '-y',
    ])
    return Vid_Res


def Sub_Aud(Vid, Aud):
    """Replace a video's audio track with another audio file (from P_MUB)."""
    Sub_Vid = replace_ext(Vid, '_Subed.mp4')
    run_cmd([
        'ffmpeg', '-i', Vid, '-i', Aud,
        '-c:v', 'copy', '-c:a', 'aac',
        '-map', '0:v:0', '-map', '1:a:0',
        '-shortest', Sub_Vid, '-y',
    ])
    return Sub_Vid


def Vid_Mon(img_path, aud_path):
    """Combine a static image and an audio file into a 1080p MP4 video (from P_MUB)."""
    vid_path = replace_ext(img_path, '_Montaj.mp4')
    run_cmd([
        'ffmpeg', '-r', '1', '-loop', '1', '-y',
        '-i', img_path, '-i', aud_path,
        '-c:v', 'libx264', '-tune', 'stillimage',
        '-c:a', 'aac', '-shortest',
        '-vf', 'scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2',
        '-pix_fmt', 'yuv420p',
        vid_path,
    ])
    try:
        thumbnail = generate_thumbnail(vid_path)
    except Exception:
        thumbnail = None
    return vid_path, thumbnail


def Audio_Compress(file_path, Rate):
    """Compress audio to target bitrate in kbps (from P_MUB, audio only; fixed missing 'k' unit)."""
    rate_str = str(Rate).strip()
    if not rate_str.lower().endswith('k'):
        rate_str = f"{rate_str}k"
    Res_File = replace_ext(file_path, '_Comp.mp3')
    run_cmd(['ffmpeg', '-i', file_path, '-b:a', rate_str, '-vn', Res_File, '-y'])
    return Res_File


def Media_Speed(file_path, Rate):
    """Speed up or slow down audio/video (from P_MUB; fixed setpts & atempo math)."""
    rate_val = float(Rate)
    if file_path.lower().endswith(Audio_Forms):
        Res_File = replace_ext(file_path, '_Speed.mp3')
        run_cmd([
            'ffmpeg', '-i', file_path,
            '-filter:a', f'atempo={rate_val}',
            '-vn', Res_File, '-y',
        ])
    else:
        Res_File = replace_ext(file_path, '_Speed.mp4')
        pts_factor = round(1.0 / rate_val, 4)
        filter_complex = f'[0:v]setpts={pts_factor}*PTS[v];[0:a]atempo={rate_val}[a]'
        run_cmd([
            'ffmpeg', '-i', file_path,
            '-filter_complex', filter_complex,
            '-map', '[v]', '-map', '[a]',
            Res_File, '-y',
        ])
    return Res_File


def Aud_Scatter(File, Seg_Per_Sec):
    """Split an audio file into segments of Seg_Per_Sec seconds (from P_MUB)."""
    Parts_Dir = replace_ext(File, '_Parts') + '/'
    Check_Dir(Parts_Dir)
    mp3_file = Mp3_Conv(File)
    run_cmd([
        'ffmpeg', '-i', mp3_file,
        '-f', 'segment', '-segment_time', str(Seg_Per_Sec),
        '-c', 'copy', f'{Parts_Dir}rmvd%09d.mp3', '-y',
    ])
    if os.path.isfile(mp3_file):
        os.remove(mp3_file)
    return Parts_Dir


def Get_Stream_Dur(File):
    """Return media duration in integer seconds for audio or video (from P_MUB)."""
    if os.path.basename(File).lower().endswith(Audio_Forms) and audioread is not None:
        try:
            with audioread.audio_open(File) as f:
                return int(f.duration)
        except Exception:
            pass
    try:
        cap = cv2.VideoCapture(File)
        fps = cap.get(cv2.CAP_PROP_FPS)
        totalNoFrames = cap.get(cv2.CAP_PROP_FRAME_COUNT)
        cap.release()
        if fps > 0:
            return int(totalNoFrames // fps)
    except Exception:
        pass
    try:
        res = subprocess.run(
            ['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
             '-of', 'default=noprint_wrappers=1:nokey=1', File],
            capture_output=True, text=True, check=False,
        )
        return int(float(res.stdout.strip()))
    except Exception:
        return 0


def Msg_Dur(Msg):
    if Msg.audio and Msg.audio.duration:
        return int(Msg.audio.duration)
    elif Msg.video and Msg.video.duration:
        return int(Msg.video.duration)
    elif Msg.voice and Msg.voice.duration:
        return int(Msg.voice.duration)
    return 0


def Dur_Get(Msg, File):
    Dur = Msg_Dur(Msg)
    if Dur == 0:
        Dur = Get_Stream_Dur(File)
    return Dur


def Media_Amplify(file_path, Rate):
    Mp3_File = replace_ext(file_path, '_Amplified.mp3')
    run_cmd(['ffmpeg', '-i', file_path, '-filter:a', f'volume={Rate}dB', Mp3_File, '-y'])
    if file_path.lower().endswith(Video_Forms):
        return Vid_Mk(file_path, Mp3_File)
    return Mp3_File


#### Blur & Crop ####

def get_seconds(clock_time):
    hours = 0.0
    minutes = 0.0
    seconds = 0.0
    try:
        splitted = clock_time.strip().split(':')
        if len(splitted) == 3:
            hours, minutes, seconds = float(splitted[0]), float(splitted[1]), float(splitted[2])
        elif len(splitted) == 2:
            minutes, seconds = float(splitted[0]), float(splitted[1])
        elif len(splitted) == 1:
            seconds = float(splitted[0])
        if '.' in str(seconds):
            seconds += 0.03
    except Exception:
        pass
    return (hours * 3600) + (minutes * 60) + seconds


def Ranges_ref(Ranges, fps):
    ranges = []
    if Ranges:
        for Range in Ranges.split(' '):
            if Range.strip():
                splitted = Range.split('-')
                if len(splitted) == 2:
                    start = get_seconds(splitted[0])
                    end = get_seconds(splitted[1])
                    ranges.append([ceil(start * fps), ceil(end * fps)])
    return ranges


def isinrange(ret_num, Ranges):
    for x in Ranges:
        if x[0] <= ret_num < x[1]:
            return True
    return False


def Raw_Blur(file_path, Rate, Blur_File):
    BlurMode = Blur_File['MainBlur']
    Res_File = replace_ext(file_path, '_Blurred.mp4')
    Aud = Mp3_Conv(file_path)
    cap = cv2.VideoCapture(file_path)
    if not cap.isOpened():
        raise ValueError("Error opening video file")
    fps = cap.get(cv2.CAP_PROP_FPS)

    FullFrame = Ranges_ref(Blur_File['FullFrame'], fps)
    RightHalf = Ranges_ref(Blur_File['RightHalf'], fps)
    LeftHalf = Ranges_ref(Blur_File['LeftHalf'], fps)
    UpperHalf = Ranges_ref(Blur_File['UpperHalf'], fps)
    LowerHalf = Ranges_ref(Blur_File['LowerHalf'], fps)
    RightThird = Ranges_ref(Blur_File['RightThird'], fps)
    LeftThird = Ranges_ref(Blur_File['LeftThird'], fps)
    UpperThird = Ranges_ref(Blur_File['UpperThird'], fps)
    LowerThird = Ranges_ref(Blur_File['LowerThird'], fps)
    RightThirdLeft = Ranges_ref(Blur_File['RightThirdLeft'], fps)
    LeftThirdLeft = Ranges_ref(Blur_File['LeftThirdLeft'], fps)
    UpperThirdLeft = Ranges_ref(Blur_File['UpperThirdLeft'], fps)
    LowerThirdLeft = Ranges_ref(Blur_File['LowerThirdLeft'], fps)
    MiddleHThird = Ranges_ref(Blur_File['MiddleHThird'], fps)
    MiddleVThird = Ranges_ref(Blur_File['MiddleVThird'], fps)

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(Res_File, fourcc, fps, (width, height))
    ret_num = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        ret_num += 1

        if BlurMode == 'FullFrame' or isinrange(ret_num, FullFrame):
            frame = cv2.blur(frame, (Rate, Rate))
        if BlurMode == 'RightHalf' or isinrange(ret_num, RightHalf):
            midpoint = width // 2
            frame[0:height, midpoint:width] = cv2.blur(frame[0:height, midpoint:width], (Rate, Rate))
        if BlurMode == 'LeftHalf' or isinrange(ret_num, LeftHalf):
            midpoint = width // 2
            frame[0:height, 0:midpoint] = cv2.blur(frame[0:height, 0:midpoint], (Rate, Rate))
        if BlurMode == 'UpperHalf' or isinrange(ret_num, UpperHalf):
            midpoint = height // 2
            frame[0:midpoint, 0:width] = cv2.blur(frame[0:midpoint, 0:width], (Rate, Rate))
        if BlurMode == 'LowerHalf' or isinrange(ret_num, LowerHalf):
            midpoint = height // 2
            frame[midpoint:height, 0:width] = cv2.blur(frame[midpoint:height, 0:width], (Rate, Rate))

        if BlurMode == 'RightThird' or isinrange(ret_num, RightThird):
            midpoint = 2 * width // 3
            frame[0:height, midpoint:width] = cv2.blur(frame[0:height, midpoint:width], (Rate, Rate))
        if BlurMode == 'LeftThird' or isinrange(ret_num, LeftThird):
            midpoint = width // 3
            frame[0:height, 0:midpoint] = cv2.blur(frame[0:height, 0:midpoint], (Rate, Rate))
        if BlurMode == 'UpperThird' or isinrange(ret_num, UpperThird):
            midpoint = height // 3
            frame[0:midpoint, 0:width] = cv2.blur(frame[0:midpoint, 0:width], (Rate, Rate))
        if BlurMode == 'LowerThird' or isinrange(ret_num, LowerThird):
            midpoint = 2 * height // 3
            frame[midpoint:height, 0:width] = cv2.blur(frame[midpoint:height, 0:width], (Rate, Rate))

        if BlurMode == 'RightThirdLeft' or isinrange(ret_num, RightThirdLeft):
            midpoint = 2 * width // 3
            frame[0:height, 0:midpoint] = cv2.blur(frame[0:height, 0:midpoint], (Rate, Rate))
        if BlurMode == 'LeftThirdLeft' or isinrange(ret_num, LeftThirdLeft):
            midpoint = width // 3
            frame[0:height, midpoint:width] = cv2.blur(frame[0:height, midpoint:width], (Rate, Rate))
        if BlurMode == 'UpperThirdLeft' or isinrange(ret_num, UpperThirdLeft):
            midpoint = height // 3
            frame[midpoint:height, 0:width] = cv2.blur(frame[midpoint:height, 0:width], (Rate, Rate))
        if BlurMode == 'LowerThirdLeft' or isinrange(ret_num, LowerThirdLeft):
            midpoint = 2 * height // 3
            frame[0:midpoint, 0:width] = cv2.blur(frame[0:midpoint, 0:width], (Rate, Rate))

        if BlurMode == 'MiddleVThird' or isinrange(ret_num, MiddleVThird):
            start_x = width // 3
            end_x = 2 * width // 3
            frame[0:height, start_x:end_x] = cv2.blur(frame[0:height, start_x:end_x], (Rate, Rate))
        if BlurMode == 'MiddleHThird' or isinrange(ret_num, MiddleHThird):
            start_y = height // 3
            end_y = 2 * height // 3
            frame[start_y:end_y, 0:width] = cv2.blur(frame[start_y:end_y, 0:width], (Rate, Rate))

        out.write(frame)

    cap.release()
    out.release()
    Res_File = Vid_Mk(Res_File, Aud)
    return Res_File


def Crop_Vid(file_path, Crop_Mode):
    Res_File = replace_ext(file_path, '_Cropped.mp4')
    Aud = Mp3_Conv(file_path)
    cap = cv2.VideoCapture(file_path)
    if not cap.isOpened():
        raise ValueError("Error opening video file")
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    out_width = width
    out_height = height

    if Crop_Mode == 'RightHalf':
        out_width = width // 2
    elif Crop_Mode == 'RightThird':
        out_width = 2 * width // 3
    elif Crop_Mode == 'LeftHalf':
        out_width = width // 2
    elif Crop_Mode == 'LeftThird':
        out_width = 2 * width // 3
    elif Crop_Mode == 'UpperHalf':
        out_height = height // 2
    elif Crop_Mode == 'UpperThird':
        out_height = 2 * height // 3
    elif Crop_Mode == 'LowerHalf':
        out_height = height // 2
    elif Crop_Mode == 'LowerThird':
        out_height = 2 * height // 3

    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(Res_File, fourcc, fps, (out_width, out_height))

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        if Crop_Mode == 'RightHalf':
            frame = frame[0:height, 0:width // 2]
        elif Crop_Mode == 'RightThird':
            frame = frame[0:height, 0:2 * width // 3]
        elif Crop_Mode == 'LeftHalf':
            frame = frame[0:height, width // 2:width]
        elif Crop_Mode == 'LeftThird':
            frame = frame[0:height, width // 3:width]
        elif Crop_Mode == 'UpperHalf':
            frame = frame[height // 2:height, 0:width]
        elif Crop_Mode == 'UpperThird':
            frame = frame[height // 3:height, 0:width]
        elif Crop_Mode == 'LowerHalf':
            frame = frame[0:height // 2, 0:width]
        elif Crop_Mode == 'LowerThird':
            frame = frame[0:2 * height // 3, 0:width]
        out.write(frame)

    cap.release()
    out.release()
    Res_File = Vid_Mk(Res_File, Aud)
    return Res_File


def Media_Skip(file_path):
    Res_File = replace_ext(file_path, '_Skipped.mp3')
    run_cmd([
        'ffmpeg', '-i', file_path,
        '-af', 'silenceremove=start_periods=1:stop_periods=-1:start_threshold=-30dB:stop_threshold=-50dB:start_silence=2:stop_silence=2',
        Res_File, '-y',
    ])
    return Res_File


def Encode_Vid(File):
    Mp4_File = replace_ext(File, '_Encoded.mp4')
    run_cmd([
        'ffmpeg', '-i', File,
        '-c:a', 'aac', '-codec:v', 'h264', '-b:v', '1000k',
        Mp4_File, '-y',
    ])
    return Mp4_File


def extract_epub(epub_path):
    Res_File = replace_ext(epub_path, '.txt')
    book = epub.read_epub(epub_path)
    content_blocks = []
    for item in book.get_items_of_type(ebooklib.ITEM_DOCUMENT):
        soup = BeautifulSoup(item.get_content(), 'html.parser')
        for script_or_style in soup(["script", "style"]):
            script_or_style.decompose()
        text = soup.get_text(separator='\n', strip=True)
        if text:
            content_blocks.append(text)
    with open(Res_File, 'w', encoding='utf-8') as f:
        f.write("\n\n".join(content_blocks))
    return Res_File


def upld2arch(upldarchlist):
    Links = []
    bucketname = "Archv2_Sunnay_Upld"
    session = ia.get_session(config={'s3': {'access': access_key, 'secret': secret_key}})
    ia.upload(
        identifier=bucketname,
        files=upldarchlist,
        verbose=True,
        retries=3,
        archive_session=session,
    )
    for file in upldarchlist:
        file_name = os.path.basename(file)
        Links.append(f"https://archive.org/download/{bucketname}/{file_name}")
    return Links


def Google_Trans_Txt(TxtFile, lang_sy='ar'):
    Txt_File = replace_ext(TxtFile, '_Translated.txt')
    Check_File(Txt_File)
    with open(TxtFile, 'r', encoding='utf-8') as f:
        Text = f.read()
    Google_CTxt(TxtFile, Txt_File, Text, lang_sy, 0, 10000)
    return Txt_File


def Wrap_Text(text, num):
    if '\n' in text:
        text = text.replace('\n', '§')
    Text_list = wrap(text, num)
    for No, part in enumerate(Text_list):
        if '§' in part:
            Text_list[No] = part.replace('§', '\n')
    return Text_list


def Grap_Lang(Sym):
    for lang in g_langs:
        if Sym in lang:
            return lang.split('|')[0].strip()
    return Sym


def fixtextparts(Textlist):
    TList = []
    rest = ''
    for Num, part in enumerate(Textlist):
        if rest.strip():
            part = rest + ' ' + part
            rest = ''
        if Num != len(Textlist) - 1:
            if '.' in part:
                rest = part.split('.')[-1].strip()
                res = part[:-len(rest) - 1]
            elif '\n' in part:
                rest = part.split('\n')[-1].strip()
                res = part[:-len(rest) - 1]
            else:
                res = part
        else:
            res = part
        TList.append(res)
    return TList


def check_gtrans_dict(user_id, file_name):
    data = "Tasks"
    doc = MUB_Db.Col.find_one({"_id": data})
    if doc is None or "gtrans" not in doc:
        MUB_Db.Col.update_one({"_id": data}, {"$set": {"gtrans": {}}}, upsert=True)
        doc = MUB_Db.Col.find_one({"_id": data})

    gtrans_data = doc.get("gtrans", {})
    user_key = str(user_id)
    if user_key not in gtrans_data or not isinstance(gtrans_data.get(user_key), dict):
        MUB_Db.Col.update_one({"_id": data}, {"$set": {f"gtrans.{user_key}": {}}}, upsert=True)
        doc = MUB_Db.Col.find_one({"_id": data})
        gtrans_data = doc.get("gtrans", {})

    user_data = gtrans_data.get(user_key, {})
    file_key = str(file_name)
    if file_key not in user_data or not isinstance(user_data.get(file_key), dict):
        MUB_Db.Col.update_one(
            {"_id": data},
            {"$set": {f"gtrans.{user_key}.{file_key}": {"msg_id": 0, "part": 0}}},
            upsert=True,
        )
    else:
        file_obj = user_data.get(file_key, {})
        update_fields = {}
        if "msg_id" not in file_obj:
            update_fields[f"gtrans.{user_key}.{file_key}.msg_id"] = 0
        if "part" not in file_obj:
            update_fields[f"gtrans.{user_key}.{file_key}.part"] = 0
        if update_fields:
            MUB_Db.Col.update_one({"_id": data}, {"$set": update_fields}, upsert=True)


def get_msgid_part(user_id, file_key):
    data = "Tasks"
    doc = MUB_Db.Col.find_one({"_id": data}) or {}
    file_data = doc.get("gtrans", {}).get(user_id, {}).get(file_key, {})
    msg_id = file_data.get("msg_id") or 0
    part = file_data.get("part") or 0
    return msg_id, part


def add_msgid_part(user_key, file_key, new_msg_id, new_part):
    data = "Tasks"
    MUB_Db.Col.update_one(
        {"_id": data},
        {
            "$set": {
                f"gtrans.{user_key}.{file_key}.msg_id": new_msg_id,
                f"gtrans.{user_key}.{file_key}.part": new_part,
            }
        },
        upsert=True,
    )


def parse_retry_seconds(err_str):
    try:
        if 'retry' in err_str:
            time_str = err_str.split('retry')[1].strip().split()[0].replace('"', '').replace("'", "")
        else:
            time_str = err_str.strip()
        if time_str.isdigit():
            return int(time_str)
        if ':' in time_str:
            parts = list(map(float, time_str.split(':')))
            if len(parts) == 3:
                return int((parts[0] * 3600) + (parts[1] * 60) + parts[2])
            elif len(parts) == 2:
                return int((parts[0] * 60) + parts[1])
        total = 0
        hours = re.search(r'(\d+)\s*h', time_str, re.IGNORECASE)
        minutes = re.search(r'(\d+)\s*m', time_str, re.IGNORECASE)
        if hours:
            total += int(hours.group(1)) * 3600
        if minutes:
            total += int(minutes.group(1)) * 60
        seconds_match = re.search(r'(?:m\s*(\d+)|(\d+)\s*s)', time_str, re.IGNORECASE)
        if seconds_match:
            sec_val = seconds_match.group(1) or seconds_match.group(2)
            if sec_val:
                total += int(sec_val)
        else:
            parts_m = time_str.split('m')
            if len(parts_m) > 1:
                tail = parts_m[-1].strip().lower().replace('s', '')
                if tail.isdigit():
                    total += int(tail)
        if total > 0:
            return total
    except Exception:
        pass
    return 60


def save_txt(TxtFile, Textlist):
    Parts = []
    for Num, part in enumerate(Textlist):
        Txt_Part = replace_ext(TxtFile.replace(' ', '_'), f'_P0000{Num}.txt')
        with open(Txt_Part, 'w', encoding='utf-8') as tp:
            tp.write(part)
        Parts.append(Txt_Part)
    return Parts


def Gemini_Trans_Txt(Msg, TxtFile, lang_sy='ar'):
    Txt_File = replace_ext(TxtFile, '_Translated.txt')
    Gemini_CTxt(Msg, TxtFile, lang_sy, 0, 20000)
    return Txt_File


def Gemini_CTxt(Msg, TxtFile, lang_sy, Req_Count=0, Limit=20000):
    Txt_File = replace_ext(TxtFile, '_Translated.txt')
    with open(TxtFile, 'r', encoding='utf-8') as f:
        Text = f.read()
    if len(Text) > Limit:
        Textlist = Wrap_Text(Text, Limit)
        del Text
        Textlist = fixtextparts(Textlist)
        Parts = save_txt(TxtFile, Textlist)
        Textlist.clear()
        user_id = str(Msg.from_user.id)
        file_name = os.path.splitext(os.path.basename(TxtFile))[0].split('_')[0]
        check_gtrans_dict(user_id, file_name)
        msg_id, num = get_msgid_part(user_id, file_name)
        if msg_id == 0:
            rep = f"عدد الأجزاء ( 0 | {len(Parts)} )"
            with open(Txt_File, "a", encoding='utf-8') as f:
                f.write('.')
                f.flush()
            Msg_Reply = Msg.reply_document(Txt_File, caption=rep)
            add_msgid_part(user_id, file_name, Msg_Reply.id, 0)
        else:
            Msg_Reply = Get_Msg(bot, user_id, msg_id)
            dl_path = os.path.dirname(TxtFile)
            ResF = File_Dl(Msg_Reply, dl_path)
            with open(ResF, 'r', encoding='utf-8') as rf:
                Res_T = rf.read()
            with open(Txt_File, "a", encoding='utf-8') as f:
                f.write(Res_T)
                f.flush()

        for Num, Part in enumerate(Parts):
            if Num >= num:
                with open(Txt_File, 'a', encoding='utf-8') as f:
                    Res_Text, Req_Count = Gemini_BTxt(Part, Req_Count, lang_sy)
                    if Res_Text == 'ERROR':
                        with open(Part, 'r', encoding='utf-8') as pf:
                            ptext = pf.read()
                        Res_Text, Req_Count = Gemini_Trans(ptext, lang_sy, Req_Count)

                    if Res_Text == 'ERROR':
                        New_Limit = Limit - 1000
                        if New_Limit > 0:
                            return Gemini_CTxt(Msg, TxtFile, lang_sy, Req_Count, New_Limit)
                        else:
                            Rest_File = replace_ext(TxtFile, '_Res.txt')
                            with open(Rest_File, 'w', encoding='utf-8') as Rf:
                                for sec in Parts[Num:]:
                                    with open(sec, 'r', encoding='utf-8') as sf:
                                        Rf.write(sf.read())
                            Upld_File(Txt_File, Msg)
                            Upld_File(Rest_File, Msg)
                            Msg.reply('انتهت توكنات اليوم 🌿')
                            return

                    f.write(Res_Text + '\n')
                    f.flush()
                    add_msgid_part(user_id, file_name, Msg_Reply.id, Num + 1)
                    rep = f"عدد الأجزاء ( {Num + 1} | {len(Parts)} )"
                    Msg_Reply.edit_media(media=InputMediaDocument(Txt_File, caption=rep))

        Msg_Reply.delete()
        Upld_File(Txt_File, Msg)
        MUB_Db.Col.update_one({"_id": "Tasks"}, {"$unset": {f"gtrans.{user_id}.{file_name}": ""}})
    else:
        Res_Text, Req_Count = Gemini_BTxt(TxtFile, Req_Count, lang_sy)
        if Res_Text == 'ERROR':
            Res_Text, Req_Count = Gemini_Trans(Text, lang_sy, Req_Count)
        if Res_Text == 'ERROR':
            New_Limit = Limit - 1000
            if New_Limit > 0:
                return Gemini_CTxt(Msg, TxtFile, lang_sy, Req_Count, New_Limit)
            else:
                Msg.reply('انتهت توكنات اليوم 🌿')
                return
        with open(Txt_File, 'w', encoding='utf-8') as f:
            f.write(Res_Text)
        Upld_File(Txt_File, Msg)


def Gemini_BTxt(TxtFile, Req_Count, lang_sy='ar', Api_Index=0):
    if not Apis:
        return 'ERROR', Req_Count
    client = genai.Client(api_key=Apis[Api_Index])
    F_L = Grap_Lang(lang_sy)
    Translate_Prompt = f"ترجم هذا الملف النصي بأكمله بدقة إلى {F_L}  👇\n"
    try:
        file = client.files.upload(file=TxtFile)
        response = client.models.generate_content(model=Gemini_Model, contents=[Translate_Prompt, file])
        Res = Rmv_Trans(response.text)
        with open(TxtFile, 'r', encoding='utf-8') as f:
            orig = f.read()
        Res = Res + Tr_linebreak + orig + Tr_linebreak
        Req_Count += 1
        return Res, Req_Count
    except Exception:
        Req_Count += 1
        New_Index = Api_Index + 1
        if New_Index < len(Apis):
            if Req_Count % 15 == 0:
                time.sleep(60)
            return Gemini_BTxt(TxtFile, Req_Count, lang_sy, New_Index)
        return 'ERROR', Req_Count


def Gemini_Trans(Text, lang_sy='ar', Req_Count=0, Api_Index=0):
    if not Apis:
        return 'ERROR', Req_Count
    client = genai.Client(api_key=Apis[Api_Index])
    F_L = Grap_Lang(lang_sy)
    Translate_Prompt = f"ترجم هذا النص بأكمله بدقة إلى {F_L}  👇\n" + Text
    try:
        response = client.models.generate_content(model=Gemini_Model, contents=Translate_Prompt)
        Req_Count += 1
        Res = Rmv_Trans(response.text)
        Res = Res + Tr_linebreak + Text + Tr_linebreak
        return Res, Req_Count
    except Exception:
        Req_Count += 1
        New_Index = Api_Index + 1
        if New_Index < len(Apis):
            if Req_Count % 15 == 0:
                time.sleep(60)
            return Gemini_Trans(Text, lang_sy, Req_Count, New_Index)
        return 'ERROR', Req_Count


def Google_CTxt(TxtFile, Txt_File, Text, lang_sy, Req_Count=0, Limit=20000):
    rest = ''
    with open(Txt_File, 'a', encoding='utf-8') as f:
        if len(Text) > Limit:
            Textlist = Wrap_Text(Text, Limit)
            for Num, part in enumerate(Textlist):
                if rest.strip():
                    part = rest + ' ' + part
                    rest = ''
                if '.' in part:
                    rest = part.split('.')[-1].strip()
                    part = part[:-len(rest) - 1]
                elif '\n' in part:
                    rest = part.split('\n')[-1].strip()
                    part = part[:-len(rest) - 1]
                Txt_Part = replace_ext(TxtFile, f'_P0000{Num}.txt')
                with open(Txt_Part, 'w', encoding='utf-8') as pf:
                    pf.write(part)
                Res_Text, Req_Count = asyncio.run(Google_BTxt(Txt_Part, Req_Count, lang_sy))
                if Res_Text == 'None':
                    os.remove(Txt_Part)
                    Limit = Limit - 1000
                    if Limit > 0:
                        return Google_CTxt(TxtFile, Txt_File, Text, lang_sy, Req_Count, Limit)
                    return
                f.write(Res_Text)
                os.remove(Txt_Part)
        else:
            Res_Text, Req_Count = asyncio.run(Google_BTxt(TxtFile, Req_Count, lang_sy))
            f.write(Res_Text)


def Rmv_Trans(Res):
    return '\n'.join(
        line for line in Res.split('\n')
        if not any(x in line.lower() for x in ('ترجم', 'translat'))
    )


async def Google_BTxt(TxtFile, Req_Count, lang_sy='ar'):
    try:
        with open(TxtFile, 'r', encoding='utf-8') as f:
            Text = f.read()
        translator = Translator()
        response = await translator.translate(Text, dest=lang_sy)
        if response.text is None:
            return 'None', Req_Count + 1
        Res = Rmv_Trans(response.text) + Tr_linebreak + Text + Tr_linebreak
        return Res, Req_Count + 1
    except Exception:
        Req_Count += 1
        if Req_Count % 15 == 0:
            time.sleep(60)
        return await Google_BTxt(TxtFile, Req_Count, lang_sy) if Req_Count < 30 else ('None', Req_Count)


def is_int(val):
    try:
        int(val)
        return True
    except Exception:
        return False


def Get_Msg(bot, Chat_id, msg_id):
    try:
        return bot.get_messages(
            int(Chat_id) if is_int(Chat_id) else str(Chat_id).replace('=', '_'),
            int(msg_id),
        )
    except FloodWait as e:
        time.sleep(e.value)
        return Get_Msg(bot, Chat_id, msg_id)
    except Exception as err:
        try:
            bot.send_message(-1001655903083, str(err))
        except Exception:
            pass
        return None


def Vid_Merge(Vid_Txt):
    Vid_File = replace_ext(Vid_Txt, '_VMerged.mkv')
    run_cmd(['ffmpeg', '-f', 'concat', '-safe', '0', '-i', Vid_Txt, '-c', 'copy', Vid_File, '-y'])
    return Vid_File


def Aud_Merge(Txt_File):
    Mp3_File = replace_ext(Txt_File, '_Merged.mp3')
    run_cmd(['ffmpeg', '-f', 'concat', '-safe', '0', '-i', Txt_File, Mp3_File, '-y'])
    if os.path.isfile(Txt_File):
        os.remove(Txt_File)
    return Mp3_File


def Send_Text_Res(Media_Msg, Text):
    if len(Text) <= 4069:
        Text += "\n\n@Multi_Usage_Sunnay_Bot"
        if Text.strip():
            Media_Msg.reply(Text, reply_to_message_id=Media_Msg.id)
    else:
        textlist = wrap(Text.replace('\n', '$'), 4069)
        for part in textlist:
            Flood_Wait_fix(Media_Msg, part.replace('$', '\n'))


def Flood_Wait_fix(Media_Msg, part):
    try:
        Media_Msg.reply(part)
    except FloodWait as err:
        time.sleep(err.value)
        return Flood_Wait_fix(Media_Msg, part)


def Merge_Images_UP(file1, file2):
    image1 = Image.open(file1)
    image2 = Image.open(file2)
    (width1, height1) = image1.size
    (width2, height2) = image2.size
    result_width = max(width1, width2)
    if width1 > width2:
        aspectoheight2 = (result_width * height2) / width2
        result_height = height1 + int(aspectoheight2)
        result = Image.new('RGB', (result_width, result_height))
        iso1 = image1.resize((result_width, height1))
        iso2 = image2.resize((result_width, int(aspectoheight2)))
        result.paste(iso1, box=(0, 0))
        result.paste(iso2, box=(0, height1))
    else:
        aspectoheight1 = (result_width * height1) / width1
        result_height = int(aspectoheight1) + height2
        result = Image.new('RGB', (result_width, result_height))
        iso1 = image1.resize((result_width, int(aspectoheight1)))
        iso2 = image2.resize((result_width, height2))
        result.paste(iso1, box=(0, 0))
        result.paste(iso2, box=(0, int(aspectoheight1)))
    outimg = replace_ext(file2, '_Merged.jpg')
    result.save(outimg)
    os.remove(file1)
    os.remove(file2)
    return outimg


def Merge_Images_SBS(file1, file2):
    image1 = Image.open(file1)
    image2 = Image.open(file2)
    (width1, height1) = image1.size
    (width2, height2) = image2.size
    result_height = max(height1, height2)
    if height1 > height2:
        aspectowidth2 = (result_height * width2) / height2
        result_width = width1 + int(aspectowidth2)
        result = Image.new('RGB', (result_width, result_height))
        iso1 = image1.resize((width1, result_height))
        iso2 = image2.resize((int(aspectowidth2), result_height))
        result.paste(iso1, box=(0, 0))
        result.paste(iso2, box=(width1, 0))
    else:
        aspectowidth1 = (result_height * width1) / height1
        result_width = width2 + int(aspectowidth1)
        result = Image.new('RGB', (result_width, result_height))
        iso1 = image1.resize((int(aspectowidth1), result_height))
        iso2 = image2.resize((width2, result_height))
        result.paste(iso1, box=(0, 0))
        result.paste(iso2, box=(int(aspectowidth1), 0))
    outimg = replace_ext(file2, '_Merged.jpg')
    result.save(outimg)
    os.remove(file1)
    os.remove(file2)
    return outimg


def Fix_Image_Dim(input_path, max_dimension=1280):
    output_path = replace_ext(input_path, '_Resized.jpg')
    with Image.open(input_path) as img:
        width, height = img.size
        if width > max_dimension or height > max_dimension:
            if width > height:
                new_width = max_dimension
                new_height = int(height * (max_dimension / width))
            else:
                new_height = max_dimension
                new_width = int(width * (max_dimension / height))
            img = img.resize((new_width, new_height), Image.LANCZOS)
        if img.mode in ('RGBA', 'LA') or (img.mode == 'P' and 'transparency' in img.info):
            background = Image.new('RGB', img.size, (255, 255, 255))
            background.paste(img, mask=img.split()[-1])
            img = background
        img.save(output_path, 'JPEG', quality=85)
    os.remove(input_path)
    return output_path


def generate_thumbnail(video_path):
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise FileNotFoundError(f"Cannot open video file: {video_path}")
    total_frames = cap.get(cv2.CAP_PROP_FRAME_COUNT)
    fps = cap.get(cv2.CAP_PROP_FPS)
    middle_sec = (total_frames / fps) / 2.0 if (fps > 0 and total_frames > 0) else 0.0
    cap.set(cv2.CAP_PROP_POS_MSEC, middle_sec * 1000)
    success, frame = cap.read()
    cap.release()
    if not success or frame is None:
        raise RuntimeError("Failed to extract frame from video.")
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    pil_image = Image.fromarray(rgb_frame)
    pil_image.thumbnail((320, 180))
    output_path = replace_ext(video_path, '.jpeg')
    pil_image.save(output_path, format="JPEG", quality=85, optimize=True)
    return output_path


def Upld_File(file, Msg, cap=' ', isRenm=False):
    try:
        if file is None or not os.path.isfile(file):
            return None
        caption = "@Multi_Usage_Sunnay_Bot" if cap == " " else f"{cap}\n\n@Multi_Usage_Sunnay_Bot"
        if file.lower().endswith(Image_forms):
            try:
                RMsg = Msg.reply_photo(file, caption=caption, reply_to_message_id=Msg.id)
            except Exception:
                file = Fix_Image_Dim(file)
                RMsg = Msg.reply_photo(file, caption=caption, reply_to_message_id=Msg.id)
        else:
            Name = get_name(Msg)
            if Name == 'None' or isRenm:
                Name = os.path.basename(file)
            Name = os.path.splitext(Name)[0].replace('_', ' ')
            caption = Name + "\n\n" + caption
            if file.lower().endswith(Video_Forms):
                Thumb = None
                try:
                    Thumb = generate_thumbnail(file)
                except Exception:
                    pass
                duration = Get_Stream_Dur(file)
                RMsg = Msg.reply_video(
                    file,
                    caption="🎥 " + caption,
                    thumb=Thumb,
                    duration=duration,
                    reply_to_message_id=Msg.id,
                )
            elif file.lower().endswith(Audio_Forms):
                duration = Get_Stream_Dur(file)
                RMsg = Msg.reply_audio(
                    file,
                    caption="🎙️ " + caption,
                    duration=duration,
                    reply_to_message_id=Msg.id,
                )
            else:
                prefix = "📙 " if file.lower().endswith(("pdf", "epub")) else "📁 "
                RMsg = Msg.reply_document(file, caption=prefix + caption, reply_to_message_id=Msg.id)
        return RMsg.id
    except FloodWait as e:
        time.sleep(e.value)
        return Upld_File(file, Msg, cap, isRenm)
    except Exception:
        return None


def Upld_Dir_Func(Extract_Dir, Msg):
    Msgs_List = []
    for file in Dir_List(Extract_Dir):
        if os.path.isfile(file):
            Msgs_List.append(Upld_File(file, Msg))
        elif os.path.isdir(file + '/'):
            Msgs_List += Upld_Dir_Func(file + '/', Msg)
    shutil.rmtree(Extract_Dir, ignore_errors=True)
    return Msgs_List


def Rmv_Dups(Dup_List):
    unique_list = []
    for i in Dup_List:
        if i not in unique_list:
            unique_list.append(i)
    return unique_list


def Create_Dir(Dir):
    os.makedirs(Dir, exist_ok=True)


def Check_Dir(Dir):
    if os.path.isdir(Dir):
        shutil.rmtree(Dir, ignore_errors=True)
    Create_Dir(Dir)


def Check_File(File):
    if os.path.isfile(File):
        os.remove(File)


def Dir_List(Dir):
    return [os.path.join(Dir, elm) for elm in sorted(os.listdir(Dir))]


def Get_Name(Msg):
    if Msg.audio:
        return Msg.audio.file_name or Msg.audio.file_id
    elif Msg.video:
        return Msg.video.file_name or Msg.video.file_id
    elif Msg.voice:
        return Msg.voice.file_id
    elif Msg.document:
        return Msg.document.file_name or Msg.document.file_id
    elif Msg.photo:
        return Msg.photo.file_id
    elif Msg.text:
        return str(Msg.id)
    return 'None'


def Txt_Merge(FilesList):
    Res_File = replace_ext(FilesList[0], '_Merged.txt')
    with open(Res_File, 'a', encoding='utf-8') as f:
        for file in FilesList:
            with open(file, 'r', encoding='utf-8') as sf:
                f.write(sf.read() + Tr_linebreak)
    return Res_File


def Multi_Op_Dl(bot, dl_path, Files_Ids, User_Id, Del_Orig=False):
    Gen_List, Msg_List = [], []
    Create_Dir(dl_path)
    for Id in Files_Ids:
        File_Msg = Get_Msg(bot, User_Id, Id)
        Msg_List.append(File_Msg)
        Gen_List.append(File_Dl(File_Msg, dl_path))
        if Del_Orig:
            File_Msg.delete()
    return Gen_List, Msg_List


def File_Dl(File_Msg, dl_path):
    Create_Dir(dl_path)
    if File_Msg.audio or File_Msg.video or File_Msg.document:
        file_name = None
        if File_Msg.audio:
            file_name = File_Msg.audio.file_name
        elif File_Msg.video:
            file_name = File_Msg.video.file_name
        elif File_Msg.document:
            file_name = File_Msg.document.file_name
        if not file_name:
            Name = str(File_Msg.id)
            Ex = '.mp3' if File_Msg.audio else ('.mp4' if File_Msg.video else '')
        else:
            Name, Ex = os.path.splitext(file_name)
        custom_name = os.path.join(dl_path, f"{Name}_{random.randint(1, 1000)}{Ex}")
        return File_Msg.download(file_name=custom_name)
    return File_Msg.download(file_name=dl_path)


def Zip_Func(dir_path):
    first_item = sorted(os.listdir(dir_path))[0]
    Zip_File = os.path.splitext(first_item)[0]
    shutil.make_archive(base_name=Zip_File, format='zip', root_dir=dir_path)
    return Zip_File + '.zip'


def Txt_Trim(Txt_File, Start_Word, End_Word):
    Start_Word = Start_Word.strip()
    End_Word = End_Word.strip()
    Res_File = replace_ext(Txt_File, '_Trimmed.txt')
    with open(Txt_File, 'r', encoding='utf-8') as f:
        Orig_Text = f.read()
    start_index = Orig_Text.find(Start_Word)
    if start_index == -1:
        return None
    raw_end = Orig_Text.find(End_Word, start_index)
    if raw_end == -1:
        return None
    end_index = raw_end + len(End_Word)
    with open(Res_File, 'w', encoding='utf-8') as f:
        f.write(Orig_Text[start_index:end_index])
    return Res_File


def Pdf_Compress(File):
    pdf_file = replace_ext(File, '_Compressed.pdf')
    Extract_Dir = Pdf_Extract(File)
    img_list = [Fix_Image_Dim(img) for img in Dir_List(Extract_Dir)]
    Pdf_File = Pdf_Make(img_list)
    os.rename(Pdf_File, pdf_file)
    return pdf_file


def Pdf_Margin(Pdf_File):
    Pdf_Cut_File, exit_code, stdout_str, stderr_str = crop(
        ["-p4", "10", "10", "10", "10", Pdf_File], string_io=True, quiet=False
    )
    return Pdf_Cut_File


def Pdf_Page_Num(File):
    return len(PdfReader(File).pages)


def Pdf_Make(Img_List):
    Pdf_File = replace_ext(Img_List[-1], '_Created.pdf')
    try:
        with open(Pdf_File, "wb") as f:
            f.write(img2pdf.convert(Img_List))
    except Exception:
        Imgs = [Image.open(Img).convert("RGB") for Img in Img_List]
        if len(Imgs) == 1:
            Imgs[0].save(Pdf_File)
        else:
            Imgs[0].save(Pdf_File, save_all=True, append_images=Imgs[1:])
    return Pdf_File


def Grap_PicDir(Dir, Img_list=None):
    if Img_list is None:
        Img_list = []
    for Obj in os.listdir(Dir):
        full = os.path.join(Dir, Obj)
        if os.path.isfile(full):
            if Obj.lower().endswith(Image_forms) and os.path.getsize(full) > 1024:
                Img_list.append(full)
        else:
            Grap_PicDir(full, Img_list)
    return Img_list


def Pdf_Merge(Files_List):
    Pdf_File = replace_ext(Files_List[-1], '_Merged.pdf')
    Merger = PdfWriter()
    for Elm in Files_List:
        Merger.append(Elm)
    Merger.write(Pdf_File)
    return Pdf_File


def Pdf_Trim(File, Reader, Start, End):
    Writer = PdfWriter()
    Res = replace_ext(File, '_Trim.pdf')
    for page_num, page in enumerate(Reader.pages, 1):
        if Start <= page_num <= End:
            Writer.add_page(page)
    with open(Res, 'wb') as f:
        Writer.write(f)
    return Res


def Pdf_Page(File, Reader, Page):
    Writer = PdfWriter()
    Writer.add_page(Reader.pages[Page - 1])
    Res = replace_ext(File, '_Trim.pdf')
    with open(Res, 'wb') as f:
        Writer.write(f)
    return Res


def Pdf_Extract(File):
    Extract_Dir = replace_ext(File, '') + '/Extract_Dir/'
    Check_Dir(Extract_Dir)
    pdf = pdfium.PdfDocument(File)
    for i, page in enumerate(pdf):
        image = page.render(scale=3).to_pil()
        image.save(os.path.join(Extract_Dir, f"page_{i + 1:04d}.jpeg"))
    return Extract_Dir


def Unlock_Pdf(File):
    Unlocked_File = replace_ext(File, '_Unlocked.pdf')
    compressed = Pdf_Compress(File)
    os.rename(compressed, Unlocked_File)
    return Unlocked_File


def Get_File(Dl_Dir, File_Ex):
    for file in os.listdir(Dl_Dir):
        if file.lower().endswith(File_Ex):
            return os.path.abspath(os.path.join(Dl_Dir, file))
    return None


def pdf_ocr_func(Ocr_Path):
    Extract_Dir = Pdf_Extract(Ocr_Path)
    Text_File = replace_ext(Ocr_Path, '.txt')
    with open(Text_File, 'a', encoding='utf-8') as f:
        for img in Dir_List(Extract_Dir):
            Txt, _ = Ocr_Func(img)
            with open(Txt, 'r', encoding='utf-8') as tf:
                Text = tf.read()
            if not Text.strip():
                os.remove(Txt)
                time.sleep(5)
                Txt, _ = Ocr_Func(img)
                with open(Txt, 'r', encoding='utf-8') as tf:
                    Text = tf.read()
            f.write(Text + T_linebreak)
            os.remove(Txt)
    return Text_File


def Ocr_Func(Ocr_Path):
    ServAcc_File = 'servac.json'
    if not os.path.isfile(ServAcc_File):
        clean_string = Serv_Acc.replace("\xa0", " ")
        data = json.loads(clean_string)
        with open(ServAcc_File, 'w', encoding='utf-8') as f:
            f.write(json.dumps(data, indent=2))
    Dir_Path = os.path.dirname(Ocr_Path) + '/'
    abs_serv_acc = os.path.abspath(ServAcc_File)
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = abs_serv_acc
    cmd = [
        'tahweel', Ocr_Path,
        '--service-account-credentials', abs_serv_acc,
        '--pdf2image-thread-count', '8',
        '--processor-max-workers', '8',
        '--txt-page-separator', '🟥',
    ]
    subprocess.run(cmd, cwd=Dir_Path, env=os.environ, check=False)
    return Get_File(Dir_Path, 'txt'), Get_File(Dir_Path, 'docx')


def Callback_Add(CallbackQuery):
    Quee = MUB_Db.Grap_Values("Tasks", "MainQ")
    replied = CallbackQuery.edit_message_text(f"تمت الإضافة للصف  \n\n ترتيبك هو {len(Quee) + 1} ☕ ")
    Item = CallbackQuery.data + f'_{replied.id}_{CallbackQuery.from_user.id}'
    Item_add(Item)


def Item_add(Item):
    MUB_Db.Insert_Item("Tasks", "MainQ", Item)
    if not globals()["Public_Loop"]:
        Multi_loop()


def Mp3_Conv(File):
    Mp3_File = replace_ext(File, '_Conv.mp3')
    run_cmd(['ffmpeg', '-i', File, '-q:a', '0', '-map', 'a', Mp3_File, '-y'])
    return Mp3_File


def Pdf_Cases(Case, File, Reader, Msg):
    if any(x in Case for x in ('-', '/')):
        Sep = '-' if '-' in Case else '/'
        point_list = Case.split(Sep)
        Start, End = int(point_list[0]), int(point_list[1])
        Pdf_File = Pdf_Trim(File, Reader, Start, End)
        Upld_File(Pdf_File, Msg, f"`{Start}` to `{End}`")
    else:
        Pdf_File = Pdf_Page(File, Reader, int(Case))
        Extract_Dir = Pdf_Extract(Pdf_File)
        Upld_Dir_Func(Extract_Dir, Msg)


def Universal_Concat(message, Merge_Quee, Method):
    User_Id = message.from_user.id
    Merge_Quee[Method][1].append(str(message.id))
    method = Method.split('_')[0]
    Word, Cmd, C_Cmd, process, Type = 'الملفات', '', '', 'الدمج', 'ملفاً'
    if method == 'Zip':
        Word, Cmd, C_Cmd, process, Type = 'الملفات', '/Z_Finish', '/Z_Clear', 'الحزم', 'ملفاً'
    elif method == 'ToArch':
        Word, Cmd, C_Cmd, process, Type = 'الملفات', '/AU_Finish', '/AU_Clear', 'الرفع', 'ملفاً'
    elif message.text:
        Word, Type = 'النصوص', 'نصاً'
        if method == 'Trans':
            Cmd, C_Cmd, process = '/FTranslate', '/cancel_translate', 'الترجمة'
        elif method == 'TTS':
            Cmd, C_Cmd, process = '/FTTS', '/cancel_tts', 'التحويل'
    elif message.photo:
        Word, Type = 'الصور', 'صورة'
        Cmd, C_Cmd, process = ('/IM_Finish', '/IM_Clear', 'الدمج') if method == 'IMerge' else ('/IP_Finish', '/IP_Clear', 'صناعة pdf')
    elif message.audio or message.voice:
        Word, Cmd, C_Cmd, process, Type = 'الصوتيات', '/A_Finish', '/A_Clear', 'الدمج', 'صوتية'
    elif message.video:
        Word, Cmd, C_Cmd, process, Type = 'الفيديوهات', '/V_Finish', '/V_Clear', 'الدمج', 'فيديو'
    elif message.document and message.document.file_name:
        fname = message.document.file_name.lower()
        if fname.endswith(Image_forms):
            Word, Type = 'الصور', 'صورة'
            Cmd, C_Cmd, process = ('/IM_Finish', '/IM_Clear', 'الدمج') if method == 'IMerge' else ('/IP_Finish', '/IP_Clear', 'صناعة pdf')
        elif fname.endswith('pdf'):
            Word, Cmd, C_Cmd, process, Type = 'الملفات', '/P_Finish', '/P_Clear', 'الدمج', 'ملفاً'
        elif fname.endswith('txt'):
            Word, Cmd, C_Cmd, process, Type = 'الملفات', '/T_Finish', '/T_Clear', 'الدمج', 'ملفاً'
        elif fname.endswith(Audio_Forms):
            Word, Cmd, C_Cmd, process, Type = 'الصوتيات', '/A_Finish', '/A_Clear', 'الدمج', 'صوتية'
        elif fname.endswith(Video_Forms):
            Word, Cmd, C_Cmd, process, Type = 'الفيديوهات', '/V_Finish', '/V_Clear', 'الدمج', 'فيديو'

    M_Text = f"""
      ▪️عدد {Word} 👈 {len(Merge_Quee[Method][1])} {Type}
      ▪️بعد الانتهاء اضغط الأمر 
      {Cmd}
      ▪️لإلغاء عملية {process} ، اضغط الأمر 
      {C_Cmd}
      """
    Replied_Msg = Get_Msg(bot, User_Id, Merge_Quee[Method][0][0])
    try:
        Replied_Msg.edit_text(M_Text)
    except Exception:
        pass


def Media_Trim(file_path, Rate):
    point_list = Rate.split('-')
    strt_point = point_list[0].strip()
    end_point = point_list[1].strip()
    _, Ext = os.path.splitext(file_path)
    Res_File = replace_ext(file_path, f"_Trimmed{Ext}")
    if file_path.lower().endswith(Audio_Forms):
        run_cmd([
            'ffmpeg', '-y', '-ss', strt_point, '-to', end_point,
            '-i', file_path, '-map', '0:a', '-vn', '-c', 'copy', Res_File,
        ])
    else:
        run_cmd([
            'ffmpeg', '-y', '-ss', strt_point, '-to', end_point,
            '-i', file_path, '-c', 'copy', Res_File,
        ])
    cap = f"`{strt_point}` to `{end_point}`"
    return Res_File, cap


def time_to_seconds(time_str):
    parts = time_str.strip().split(':')
    if len(parts) == 3:
        return float(parts[0]) * 3600 + float(parts[1]) * 60 + float(parts[2])
    elif len(parts) == 2:
        return float(parts[0]) * 60 + float(parts[1])
    elif len(parts) == 1:
        return float(parts[0])
    return 0.0


def Media_Change(file_path):
    Mp3_File = replace_ext(file_path, '_Changed.mp3')
    run_cmd([
        'ffmpeg', '-i', file_path,
        '-af', 'asetrate=44100*0.75,aresample=44100,atempo=4/3',
        Mp3_File, '-y',
    ])
    if file_path.lower().endswith(Video_Forms):
        return Vid_Mk(file_path, Mp3_File)
    return Mp3_File


def Media_Change_Ranges(file_path, Ranges):
    Mp3_File = replace_ext(file_path, '_Changed.mp3')
    time_ranges = [r.strip() for r in Ranges.split('=') if '-' in r]
    intervals = sorted([
        (time_to_seconds(r.split('-')[0]), time_to_seconds(r.split('-')[1]))
        for r in time_ranges
    ])

    filter_chunks = []
    inputs_to_concat = []
    last_end = 0
    label_idx = 0

    for start, end in intervals:
        if start > last_end:
            filter_chunks.append(f"[0:a]atrim=start={last_end}:end={start},asetpts=PTS-STARTPTS[norm{label_idx}]")
            inputs_to_concat.append(f"[norm{label_idx}]")
            label_idx += 1
        filter_chunks.append(
            f"[0:a]atrim=start={start}:end={end},asetpts=PTS-STARTPTS,"
            f"asetrate=44100*0.75,aresample=44100,atempo=4/3[mod{label_idx}]"
        )
        inputs_to_concat.append(f"[mod{label_idx}]")
        label_idx += 1
        last_end = end

    filter_chunks.append(f"[0:a]atrim=start={last_end},asetpts=PTS-STARTPTS[norm{label_idx}]")
    inputs_to_concat.append(f"[norm{label_idx}]")
    label_idx += 1

    concat_str = "".join(inputs_to_concat) + f"concat=n={label_idx}:v=0:a=1[outa]"
    full_filter_complex = ";".join(filter_chunks) + ";" + concat_str

    run_cmd([
        'ffmpeg', '-i', file_path,
        '-filter_complex', full_filter_complex,
        '-map', '[outa]', Mp3_File, '-y',
    ])
    if file_path.lower().endswith(Video_Forms):
        return Vid_Mk(file_path, Mp3_File)
    return Mp3_File


def Vid_Duration(File):
    return Get_Stream_Dur(File)


###### Main Loop ######

def Multi_loop():
    Multi_Q = MUB_Db.Grap_Values("Tasks", "MainQ")
    if not Multi_Q:
        return

    globals()["Public_Loop"] = True
    while True:
        Multi_Q = MUB_Db.Grap_Values("Tasks", "MainQ")
        if not Multi_Q:
            break

        for elem in range(1, len(Multi_Q)):
            try:
                A_Reply_List = Multi_Q[elem].split('_')
                A_rp_msg_id = A_Reply_List[-2]
                A_user_id = A_Reply_List[-1]
                A_reply = Get_Msg(bot, A_user_id, A_rp_msg_id)
                if A_reply:
                    A_reply.edit_text(f"تمت الإضافة للصف \n\n ترتيبك هو {elem} ☕ ")
            except Exception:
                pass

        dl_path = None
        reply_msg = None
        try:
            C_Process = Multi_Q[0]
            msg_list = C_Process.split('_')
            msg_id = msg_list[1]
            dl_path = os.path.abspath(f'./downloads_{msg_id}_{Bot_Identifier}/') + '/'
            process = msg_list[0]
            rp_msg_id = int(msg_list[-2])
            user_id = int(msg_list[-1])
            reply_msg = Get_Msg(bot, user_id, rp_msg_id)
            File_Msg = Get_Msg(bot, user_id, msg_id)
            File_Name = str(Get_Name(File_Msg))

            if any(x in File_Name for x in ('أحمد السيد', 'أحمد_السيد', 'احمد_السيد', 'احمد السيد')):
                reply_msg.edit_text(
                    'آسف ، لا أخدم لـ [أحمد السيد](https://telegra.ph/من-هو-أحمد-السيد-03-26) 🌿',
                    disable_web_page_preview=True,
                )
            else:
                try:
                    reply_msg.edit_text("جار العمل  ☕")
                except Exception:
                    try:
                        reply_msg.delete()
                    except Exception:
                        pass
                    reply_msg = File_Msg.reply('جار العمل ☕', reply_to_message_id=File_Msg.id)

                if process == 'Det':
                    Size = 0
                    if File_Msg.audio:
                        Size = File_Msg.audio.file_size
                    elif File_Msg.voice:
                        Size = File_Msg.voice.file_size
                    elif File_Msg.video:
                        Size = File_Msg.video.file_size
                    elif File_Msg.document:
                        Size = File_Msg.document.file_size
                    Details = f"اسم الملف : \n {File_Name} \n حجم الملف : \n {round(int(Size) / (1024 * 1024), 2)} ميغا بايت  "
                    reply_msg.reply(Details, reply_to_message_id=File_Msg.id)

                elif process in ['PMerge', 'IMerge', 'PMake', 'Zip', 'TMerge', 'ToArch', 'VMerge', 'AMerge', 'Montaj', 'SubAud']:
                    Files_Ids = msg_list[1:-3] if process == 'IMerge' else msg_list[1:-2]
                    Process_List, Msg_List = Multi_Op_Dl(bot, dl_path, Files_Ids, user_id)

                    if process == 'ToArch':
                        Links = upld2arch(Process_List)
                        for ind, Link in enumerate(Links):
                            msg_obj = Msg_List[ind]
                            msg_obj.reply(text=Link, reply_to_message_id=msg_obj.id)
                    else:
                        Res_File = None
                        if process == 'PMerge':
                            Res_File = Pdf_Merge(Process_List)
                        elif process == 'TMerge':
                            Res_File = Txt_Merge(Process_List)
                        elif process == 'IMerge':
                            if len(Process_List) < 11:
                                Merge_Mode = Merge_Images_SBS if msg_list[-3] == 'SBS' else Merge_Images_UP
                                Res_File = reduce(Merge_Mode, Process_List)
                                File_Msg.reply_document(Res_File, caption="@Multi_Usage_Sunnay_Bot")
                                Res_File = None
                            else:
                                File_Msg.reply('غير مسموح بأكثر من عشر صور ')
                        elif process == 'VMerge':
                            mergtxt = replace_ext(Process_List[0], '.txt')
                            with open(mergtxt, 'w', encoding='utf-8') as mt:
                                for idx, File_Elm in enumerate(Process_List):
                                    Main_Dir = os.path.dirname(File_Elm)
                                    New_File = os.path.join(Main_Dir, f"Vid_{idx}_{random.randint(0, 1000)}.mp4")
                                    os.rename(File_Elm, New_File)
                                    mt.write(f"file '{New_File}'\n")
                            Res_File = Vid_Merge(mergtxt)
                        elif process == 'AMerge':
                            mergtxt = replace_ext(Process_List[0], '.txt')
                            with open(mergtxt, 'w', encoding='utf-8') as mt:
                                for File_Elm in Process_List:
                                    mp3_path = Mp3_Conv(File_Elm)
                                    mt.write(f"file '{mp3_path}'\n")
                            Res_File = Aud_Merge(mergtxt)
                        elif process == 'PMake':
                            Res_File = Pdf_Make(Process_List)
                        elif process == 'Zip':
                            Res_File = Zip_Func(dl_path)
                        elif process == 'Montaj':
                            Img, Aud = None, None
                            for item in Process_List:
                                if item.lower().endswith(Image_forms):
                                    Img = item
                                else:
                                    Aud = item
                            if Img and Aud:
                                Mp3_Path = Mp3_Conv(Aud)
                                Res_File, _ = Vid_Mon(Img, Mp3_Path)
                            else:
                                File_Msg.reply('يجب إرسال صورة وصوتية لإتمام المنتجة 🌿')
                        elif process == 'SubAud':
                            Vid, Aud = None, None
                            for item in Process_List:
                                if item.lower().endswith(Video_Forms):
                                    Vid = item
                                else:
                                    Aud = item
                            if Vid and Aud:
                                Res_File = Sub_Aud(Vid, Aud)
                            else:
                                File_Msg.reply('يجب إرسال فيديو وصوتية لإبدال الصوت 🌿')

                        if Res_File:
                            Upld_File(Res_File, File_Msg)
                            if process == 'Zip' and os.path.isfile(Res_File):
                                os.remove(Res_File)

                else:
                    Rate = msg_list[2]
                    is_valid_doc = (
                        File_Msg.document
                        and File_Msg.document.file_name
                        and (
                            not File_Msg.document.file_name.lower().endswith('pdf')
                            or (File_Msg.document.file_size / (1024 * 1024)) <= Ex_Pdf_Limit
                        )
                    )
                    if not (File_Msg.photo or File_Msg.text or File_Msg.video or File_Msg.audio or File_Msg.voice or is_valid_doc):
                        File_Msg.reply(f'حد الملف {Ex_Pdf_Limit} ميغا', reply_to_message_id=File_Msg.id)
                    else:
                        File = None if File_Msg.text else File_Dl(File_Msg, dl_path)

                        if process == 'Trim':
                            if '|' in Rate:
                                Rate = Rate.replace('|', ' ')
                            if File.lower().endswith(Audio_Forms + Video_Forms):
                                Cases = [c for c in Rate.split(' ') if c.strip()]
                                for Case in Cases:
                                    Res_File, cap = Media_Trim(File, Case)
                                    Upld_File(Res_File, File_Msg, cap)
                            elif File.lower().endswith('pdf'):
                                Reader = PdfReader(File)
                                Cases = [c for c in Rate.split(' ') if c.strip()]
                                for Case in Cases:
                                    Pdf_Cases(Case, File, Reader, File_Msg)
                            elif File.lower().endswith('txt'):
                                Phrase_List = Rate.split('~')
                                Res_File = Txt_Trim(File, Phrase_List[0], Phrase_List[-1])
                                if Res_File:
                                    Upld_File(Res_File, File_Msg)
                                else:
                                    File_Msg.reply('لم يتم العثور على جملة البداية أو النهاية 🌿')

                        elif process == 'Ex':
                            if File.lower().endswith('.pdf'):
                                Extract_Dir = Pdf_Extract(File)
                                Upld_Dir_Func(Extract_Dir, File_Msg)
                            elif File.lower().endswith('.zip'):
                                shutil.unpack_archive(File, dl_path)
                                os.remove(File)
                                Upld_Dir_Func(dl_path, File_Msg)
                            elif File.lower().endswith('.epub'):
                                Res_File = extract_epub(File)
                                Upld_File(Res_File, File_Msg)

                        elif process == 'Frag':
                            seg_seconds = max(1, int(Rate)) * 60
                            Parts_Dir = Aud_Scatter(File, seg_seconds)
                            for part_file in sorted(os.listdir(Parts_Dir)):
                                full_part = os.path.join(Parts_Dir, part_file)
                                Upld_File(full_part, File_Msg)

                        elif process in ['Ocr', 'Trans', 'TTS']:
                            if File_Msg.text and process in ['Trans', 'TTS']:
                                Trans_Model = msg_list[3]
                                Check_Dir(dl_path)
                                Txt_File = f"{dl_path}{str(random.randint(0, 1000)).zfill(4)}.txt"
                                Key = f"{process}_{user_id}"
                                Text_Ids = Merge_Quee[Key][1]
                                with open(Txt_File, 'a', encoding='utf-8') as f:
                                    for textid in Text_Ids:
                                        t_msg = Get_Msg(bot, user_id, textid)
                                        if t_msg and t_msg.text:
                                            f.write(t_msg.text + T_linebreak)
                                if process == "Trans":
                                    if Trans_Model == 'GTrans':
                                        Txt_File = Google_Trans_Txt(Txt_File, Rate)
                                        Upld_File(Txt_File, File_Msg)
                                    elif Trans_Model == 'Gemini':
                                        Txt_File = Gemini_Trans_Txt(File_Msg, Txt_File, Rate)
                                    with open(Txt_File, 'r', encoding='utf-8') as tf:
                                        Send_Text_Res(File_Msg, tf.read())
                                elif process == "TTS":
                                    Voice = f"{Rate}-{Trans_Model}-{msg_list[4]}"
                                    with open(Txt_File, 'r', encoding='utf-8') as tf:
                                        Text = tf.read().replace(T_linebreak, '\n')
                                    Res_File = asyncio.run(tts_ai(Text, Voice))
                                    Upld_File(Res_File, File_Msg)
                                Merge_Quee.pop(Key, None)
                            elif File:
                                if File.lower().endswith('pdf'):
                                    if File.endswith('PDF'):
                                        new_f = replace_ext(File, '.pdf')
                                        os.rename(File, new_f)
                                        File = new_f
                                    if str(user_id) in Admins or Pdf_Page_Num(File) < Ocr_Pdf_Limit:
                                        Txt_File = pdf_ocr_func(File)
                                        if process == 'Trans':
                                            Trans_Model = msg_list[3]
                                            if Trans_Model == 'GTrans':
                                                Txt_File = Google_Trans_Txt(Txt_File, Rate)
                                                Upld_File(Txt_File, File_Msg)
                                            elif Trans_Model == 'Gemini':
                                                Txt_File = Gemini_Trans_Txt(File_Msg, Txt_File, Rate)
                                        elif process == 'Ocr':
                                            Upld_File(Txt_File, File_Msg)
                                    else:
                                        File_Msg.reply(f'حد الملف {Ocr_Pdf_Limit} صفحة', reply_to_message_id=File_Msg.id)
                                else:
                                    if File.lower().endswith('txt'):
                                        Txt_File = File
                                    elif File.lower().endswith('epub'):
                                        Txt_File = extract_epub(File)
                                    elif File.lower().endswith(Image_forms):
                                        Txt_File, _ = Ocr_Func(File)

                                    Trans_Model = msg_list[3] if process == 'Trans' else None
                                    if process == 'Trans':
                                        if Trans_Model == 'GTrans':
                                            Txt_File = Google_Trans_Txt(Txt_File, Rate)
                                        elif Trans_Model == 'Gemini':
                                            Txt_File = Gemini_Trans_Txt(File_Msg, Txt_File, Rate)

                                    if File.lower().endswith(Image_forms):
                                        with open(Txt_File, 'r', encoding='utf-8') as tf:
                                            Send_Text_Res(File_Msg, tf.read())
                                    elif process == 'Ocr' or (process == 'Trans' and Trans_Model == 'GTrans'):
                                        Upld_File(Txt_File, File_Msg)

                        elif process in ('Crop', 'Blur', 'Change', 'Compress', 'Marg', 'Unlock', 'Convert', 'Silence', 'Amplify', 'Speeden', 'Slowen'):
                            Res_File = None
                            if process == 'Crop':
                                Res_File = Crop_Vid(File, Rate)
                            elif process == 'Blur':
                                key = f"{user_id}_{File_Msg.id}"
                                if File.lower().endswith(Video_Forms):
                                    Blur_File = Blur_Dict[key]
                                    Res_File = Raw_Blur(File, int(Rate), Blur_File)
                                    Blur_Dict.pop(key, None)
                            elif process == 'Change':
                                Res_File = Media_Change(File) if Rate == 'full' else Media_Change_Ranges(File, Rate)
                            elif process == 'Amplify':
                                Res_File = Media_Amplify(File, Rate)
                            elif process in ('Speeden', 'Slowen'):
                                Res_File = Media_Speed(File, Rate)
                            elif process == 'Marg':
                                if Pdf_Page_Num(File) < Ex_Pdf_Limit:
                                    Res_File = Pdf_Margin(File)
                                else:
                                    File_Msg.reply(f'حد الملف {Ex_Pdf_Limit} صفحة', reply_to_message_id=File_Msg.id)
                            elif process == 'Unlock':
                                if Pdf_Page_Num(File) < Ex_Pdf_Limit:
                                    Res_File = Unlock_Pdf(File)
                                else:
                                    File_Msg.reply(f'حد الملف {Ex_Pdf_Limit} صفحة', reply_to_message_id=File_Msg.id)
                            elif process == 'Compress':
                                # Video Compress intentionally excluded per requirement; audio & PDF supported.
                                if File.lower().endswith('pdf'):
                                    Res_File = Pdf_Compress(File)
                                elif File.lower().endswith(Audio_Forms):
                                    Res_File = Audio_Compress(File, Rate)
                            elif process == 'Convert':
                                if File.lower().endswith(Audio_Forms) or Rate == '2mp3':
                                    Res_File = Mp3_Conv(File)
                                elif Rate == '2mp4':
                                    Res_File = Encode_Vid(File)
                                else:
                                    Res_File = Mp3_Conv(File)
                            elif process == 'Silence':
                                Res_File = Media_Skip(File)

                            if Res_File:
                                Upld_File(Res_File, File_Msg)

                        elif process == 'Renm':
                            _, Ext = os.path.splitext(File)
                            Res_File = os.path.join(dl_path, f"{Rate.replace('|', ' ')}{Ext}")
                            shutil.move(File, Res_File)
                            Upld_File(Res_File, File_Msg, " ", True)

                try:
                    reply_msg.edit_text('تمت  ☑️')
                except Exception:
                    pass

        except Exception as err:
            try:
                if reply_msg:
                    reply_msg.edit_text(str(err))
            except Exception:
                pass

        if dl_path:
            Check_Dir(dl_path)
        MUB_Db.Delete_Item("Tasks", "MainQ", Multi_Q[0])
        del Multi_Q[0]

    gc.collect()
    globals()["Public_Loop"] = False


###### Bot Handlers ######

CLEAR_CMD_MAP = {
    '/P_Clear': 'PMerge',
    '/IM_Clear': 'IMerge',
    '/IP_Clear': 'PMake',
    '/A_Clear': 'AMerge',
    '/V_Clear': 'VMerge',
    '/T_Clear': 'TMerge',
    '/Z_Clear': 'Zip',
    '/AU_Clear': 'ToArch',
    '/cancel_translate': 'Trans',
    '/cancel_tts': 'TTS',
}

FINISH_CMD_MAP = {
    '/P_Finish': 'PMerge',
    '/IM_Finish': 'IMerge',
    '/IP_Finish': 'PMake',
    '/A_Finish': 'AMerge',
    '/V_Finish': 'VMerge',
    '/T_Finish': 'TMerge',
    '/Z_Finish': 'Zip',
    '/AU_Finish': 'ToArch',
    '/FTranslate': 'Trans',
    '/FTTS': 'TTS',
}


@bot.on_message(
    (
        filters.command('P_Clear') | filters.command('IM_Clear') | filters.command('A_Clear')
        | filters.command('V_Clear') | filters.command('IP_Clear') | filters.command('Z_Clear')
        | filters.command('T_Clear') | filters.command('AU_Clear') | filters.command('cancel_translate')
        | filters.command('cancel_tts')
    )
    & filters.private
)
def handle_clear_commands(bot, message):
    User_Id = message.from_user.id
    Method = CLEAR_CMD_MAP.get(message.text.strip())
    Key = f'{Method}_{User_Id}'
    if Key not in Merge_Quee:
        message.reply('لا توجد عملية نشطة لإلغائها 🌿')
        return
    try:
        Reply_Id = Merge_Quee[Key][0][0]
        Replied_Msg = Get_Msg(bot, User_Id, Reply_Id)
        if Replied_Msg:
            Replied_Msg.edit_text('تم الإلغاء ✅')
        else:
            message.reply('تم الإلغاء ✅')
    except Exception:
        message.reply('تم الإلغاء ✅')
    Merge_Quee.pop(Key, None)


@bot.on_message(
    (
        filters.command('P_Finish') | filters.command('IM_Finish') | filters.command('A_Finish')
        | filters.command('V_Finish') | filters.command('IP_Finish') | filters.command('Z_Finish')
        | filters.command('T_Finish') | filters.command('AU_Finish') | filters.command('FTranslate')
        | filters.command('FTTS')
    )
    & filters.private
)
def handle_finish_commands(bot, message):
    User_Id = message.from_user.id
    Method = FINISH_CMD_MAP.get(message.text.strip())
    Key = f'{Method}_{User_Id}'
    if Key not in Merge_Quee:
        message.reply('لا توجد عملية نشطة لإنهائها 🌿')
        return

    Replied_Msg_id = Merge_Quee[Key][0][0]
    Replied_Msg = Get_Msg(bot, User_Id, Replied_Msg_id)

    if len(Merge_Quee[Key][1]) < 2 and Method not in ('PMake', 'Zip', 'ToArch', 'Trans', 'TTS'):
        if Replied_Msg:
            Replied_Msg.edit_text("لقد أرسلت ملفاً واحداً فقط !")
        return

    if Method in ['IMerge', 'Trans', 'TTS']:
        try:
            if Replied_Msg:
                Replied_Msg.delete()
        except Exception:
            pass
        if Method == 'IMerge':
            Text = "اختر نمط الدمج "
            Modes = [['أفقياً', 'SBS'], ['رأسياً', 'UD']]
            Buttons = [[InlineKeyboardButton(m[0], callback_data=f'IMerge_{m[1]}_{User_Id}')] for m in Modes]
        else:
            if Method == 'TTS':
                process = 'التحويل'
                voices = asyncio.run(edge_tts.list_voices())
                male_shortnames = [v["ShortName"] for v in voices if v.get("Gender") == "Male"]
                langs = sorted(list(set(name.split("-")[0].lower() for name in male_shortnames)))
            else:
                process = 'الترجمة'
                langs = g_langs
            Text = f"اختر اللغة المراد {process} إليها"
            Buttons = []
            Rom_Num = max(1, int(len(langs) / 3))
            for idx, lang in enumerate(langs):
                lang_sym = lang.split('|')[-1].strip() if Method == 'Trans' else lang
                Data = f"{Method}_{message.id}_{lang_sym}"
                label = lang.split('|')[0] if Method == 'Trans' else lang
                if idx > Rom_Num - 1:
                    Buttons[idx % Rom_Num].append(InlineKeyboardButton(label, callback_data=Data))
                else:
                    Buttons.append([InlineKeyboardButton(label, callback_data=Data)])
        message.reply(text=Text, reply_markup=InlineKeyboardMarkup(Buttons))
    else:
        Quee = MUB_Db.Grap_Values("Tasks", "MainQ")
        replied = Replied_Msg.edit_text(f"تمت الإضافة للصف  \n\n ترتيبك هو {len(Quee) + 1} ☕ ")
        Msgs_ids = '_'.join(Merge_Quee[Key][1])
        Item = f"{Method}_{Msgs_ids}_{replied.id}_{User_Id}"
        Merge_Quee.pop(Key, None)
        Item_add(Item)


@bot.on_message(filters.command('start') & filters.private)
def handle_start(bot, message):
    message.reply(' أنا بوت متعدد الاستعمالات \n\n أرسل صورة أو صوتية أو فيديو أو مستند واختر ما يناسب')
    bot.set_bot_commands([
        BotCommand("start", "بدء "),
        BotCommand("translate", " تفعيل الترجمة"),
        BotCommand("cancel_translate", "إلغاء الترجمة"),
        BotCommand("start_tts", "تفعيل نص إلى صوت"),
        BotCommand("cancel_tts", "إلغاء نص إلى صوت"),
    ])


@bot.on_message((filters.command('translate') | filters.command('start_tts')) & filters.private)
def handle_mode_commands(bot, message):
    User_Id = message.from_user.id
    cmd = message.text.strip()
    if cmd == "/translate":
        Cmd, C_Cmd, Method, Word, Process, Process_2 = (
            "/FTranslate", "/cancel_translate", "Trans", "النصوص", "ترجمته", "الترجمة"
        )
    else:
        Cmd, C_Cmd, Method, Word, Process, Process_2 = (
            "/FTTS", "/cancel_tts", "TTS", "النصوص", "تحويله إلى صوت", "التحويل"
        )

    Key = f'{Method}_{User_Id}'
    Merge_Quee[Key] = [[], []]
    M_Text = f"""
       أرسل النص المراد {Process} 
         ▪️عدد {Word} 👈 0 نصاً
         ▪️بعد الانتهاء اضغط الأمر 
         {Cmd}
         ▪️لإلغاء عملية {Process_2} ، اضغط الأمر 
         {C_Cmd}
         """
    Replied = message.reply(M_Text)
    Merge_Quee[Key][0].append(Replied.id)


########################################################################

def get_name(message):
    file_name = getattr(getattr(message, message.media.value, None), "file_name", None) if message.media else None
    if not file_name:
        file_name = 'None'
    if message.voice:
        file_name = message.voice.file_unique_id + '.ogg'
    elif message.video_note:
        file_name = message.video_note.file_unique_id + '.mp4'
    return file_name


@bot.on_message(filters.private & filters.incoming & (filters.photo | filters.audio | filters.voice | filters.video | filters.document))
def handle_media_message(client, message):
    file_name = get_name(message)
    file_lower = file_name.lower()
    User_Id = message.from_user.id

    Zip_Key = f'Zip_{User_Id}'
    IMerge_Key = f'IMerge_{User_Id}'
    Pmake_Key = f'PMake_{User_Id}'
    PMerge_Key = f'PMerge_{User_Id}'
    TMerge_Key = f'TMerge_{User_Id}'
    AUpload_Key = f'ToArch_{User_Id}'
    AMerge_Key = f'AMerge_{User_Id}'
    VMerge_Key = f'VMerge_{User_Id}'
    Montaj_Key = f'Montaj_{User_Id}'
    SubAud_Key = f'SubAud_{User_Id}'

    # Two-file interactive operations from P_MUB: Montaj (image + audio) & SubAud (video + audio)
    if Montaj_Key in Merge_Quee:
        if message.photo or message.audio or message.voice or file_lower.endswith(Image_forms + Audio_Forms):
            Merge_Quee[Montaj_Key][1].append(str(message.id))
            Replied_Msg = Get_Msg(bot, User_Id, Merge_Quee[Montaj_Key][0][0])
            Quee = MUB_Db.Grap_Values("Tasks", "MainQ")
            replied = Replied_Msg.edit_text(f"تمت الإضافة للصف  \n\n ترتيبك هو {len(Quee) + 1} ☕ ")
            Msgs_ids = '_'.join(Merge_Quee[Montaj_Key][1])
            Item = f"Montaj_{Msgs_ids}_{replied.id}_{User_Id}"
            Merge_Quee.pop(Montaj_Key, None)
            Item_add(Item)
            return

    if SubAud_Key in Merge_Quee:
        if message.audio or message.voice or file_lower.endswith(Audio_Forms):
            Merge_Quee[SubAud_Key][1].append(str(message.id))
            Replied_Msg = Get_Msg(bot, User_Id, Merge_Quee[SubAud_Key][0][0])
            Quee = MUB_Db.Grap_Values("Tasks", "MainQ")
            replied = Replied_Msg.edit_text(f"تمت الإضافة للصف  \n\n ترتيبك هو {len(Quee) + 1} ☕ ")
            Msgs_ids = '_'.join(Merge_Quee[SubAud_Key][1])
            Item = f"SubAud_{Msgs_ids}_{replied.id}_{User_Id}"
            Merge_Quee.pop(SubAud_Key, None)
            Item_add(Item)
            return

    if Zip_Key in Merge_Quee:
        Universal_Concat(message, Merge_Quee, Zip_Key)
        return
    elif AUpload_Key in Merge_Quee:
        Universal_Concat(message, Merge_Quee, AUpload_Key)
        return
    elif IMerge_Key in Merge_Quee and (message.photo or file_lower.endswith(Image_forms)):
        Universal_Concat(message, Merge_Quee, IMerge_Key)
        return
    elif PMerge_Key in Merge_Quee and file_lower.endswith('pdf'):
        Universal_Concat(message, Merge_Quee, PMerge_Key)
        return
    elif Pmake_Key in Merge_Quee and (message.photo or file_lower.endswith(Image_forms)):
        Universal_Concat(message, Merge_Quee, Pmake_Key)
        return
    elif TMerge_Key in Merge_Quee and file_lower.endswith('txt'):
        Universal_Concat(message, Merge_Quee, TMerge_Key)
        return
    elif VMerge_Key in Merge_Quee and (message.video or file_lower.endswith(Video_Forms)):
        Universal_Concat(message, Merge_Quee, VMerge_Key)
        return
    elif AMerge_Key in Merge_Quee and (message.audio or message.voice or file_lower.endswith(Audio_Forms)):
        Universal_Concat(message, Merge_Quee, AMerge_Key)
        return

    if message.photo or file_lower.endswith(Image_forms):
        Options = Photo_Options + Pdf_Image_Option
    elif message.video or file_lower.endswith(Video_Forms):
        Options = Video_Options
    elif message.audio or message.voice or file_lower.endswith(Audio_Forms):
        Options = Audio_Options
    elif file_lower.endswith('pdf'):
        Options = Pdf_Options
    elif file_lower.endswith('txt'):
        Options = Pdf_Txt_Option
    elif file_lower.endswith('epub'):
        Options = Epub_Opts
    elif file_lower.endswith('zip'):
        Options = Ex_Opt + Other_Options
    else:
        Options = Other_Options

    if str(User_Id) in Admins and not any(item in Options for item in Premium_Opts):
        Options = Options + Premium_Opts

    CHOOSE_UR_BUTTONS = []
    for Index, option in enumerate(Options):
        if Index > 6:
            CHOOSE_UR_BUTTONS[(Index - 1) % 6].append(
                InlineKeyboardButton(option[0], callback_data=f"{option[1]}_{message.id}")
            )
        else:
            CHOOSE_UR_BUTTONS.append(
                [InlineKeyboardButton(option[0], callback_data=f"{option[1]}_{message.id}")]
            )

    CHOOSE_UR_BUTTONS = Rmv_Dups(CHOOSE_UR_BUTTONS)
    message.reply(
        text="اختر ما تريد ",
        reply_markup=InlineKeyboardMarkup(CHOOSE_UR_BUTTONS),
        reply_to_message_id=message.id,
    )


#####################################

@bot.on_callback_query()
def callback_query(CLIENT, CallbackQuery):
    User_Id = CallbackQuery.from_user.id
    Quee = MUB_Db.Grap_Values("Tasks", "MainQ")
    Callback_List = CallbackQuery.data.split('_')
    Method = Callback_List[0]
    Msg_Id = Callback_List[1]
    file_msg = None if Msg_Id in ('SBS', 'UD') else Get_Msg(bot, User_Id, Msg_Id)

    if Method == 'Yes':
        CallbackQuery.edit_message_text("أهلا بك 🌿 ")

    elif Method in ('Montaj', 'SubAud'):
        Key = f'{Method}_{User_Id}'
        Merge_Quee[Key] = [[], [Callback_List[-1]]]
        if Method == 'Montaj':
            if file_msg and (file_msg.photo or get_name(file_msg).lower().endswith(Image_forms)):
                Word = 'الصوتية'
            else:
                Word = 'الصورة'
            M_Text = f'الآن أرسل {Word} 🌿'
        else:
            M_Text = 'الآن أرسل الصوتية 🌿'
        Replied = CallbackQuery.edit_message_text(M_Text)
        Merge_Quee[Key][0].append(Replied.id)

    elif Method in ('PMake', 'PMerge', 'IMerge', 'Zip', 'TMerge', 'ToArch', 'VMerge', 'AMerge'):
        if Method == 'IMerge' and Msg_Id in ('SBS', 'UD'):
            replied = CallbackQuery.edit_message_text(f"تمت الإضافة للصف  \n\n ترتيبك هو {len(Quee) + 1} ☕ ")
            Key = f'IMerge_{User_Id}'
            Msgs_ids = '_'.join(Merge_Quee[Key][1])
            Item = f"IMerge_{Msgs_ids}_{Msg_Id}_{replied.id}_{User_Id}"
            Merge_Quee.pop(Key, None)
            Item_add(Item)
            return

        cfg = {
            'PMerge': ('الملفات', '/P_Finish', '/P_Clear'),
            'Zip': ('الملفات', '/Z_Finish', '/Z_Clear'),
            'ToArch': ('الملفات', '/AU_Finish', '/AU_Clear'),
            'TMerge': ('الملفات', '/T_Finish', '/T_Clear'),
            'IMerge': ('الصور', '/IM_Finish', '/IM_Clear'),
            'PMake': ('الصور', '/IP_Finish', '/IP_Clear'),
            'VMerge': ('الفيديوهات', '/V_Finish', '/V_Clear'),
            'AMerge': ('الصوتيات', '/A_Finish', '/A_Clear'),
        }
        Word, Cmd, C_Cmd = cfg[Method]
        Key = f'{Method}_{User_Id}'
        Merge_Quee[Key] = [[], [Callback_List[-1]]]
        M_Text = f"""
      ▪️عدد {Word} 👈 {len(Merge_Quee[Key][1])} ملفاً
      ▪️بعد الانتهاء اضغط الأمر 
      {Cmd}
      ▪️لإلغاء عملية الدمج ، اضغط الأمر 
      {C_Cmd}
      """
        Replied = CallbackQuery.edit_message_text(M_Text)
        Merge_Quee[Key][0].append(Replied.id)

    elif Method == 'Crop':
        key = f'{User_Id}_{file_msg.id}'
        callback_dict[key] = CallbackQuery.data.strip()
        CallbackQuery.message.delete()
        Text = 'اختر نمط الـCrop \n\n سيتم بتر الجزء المختار من المقطع'
        Buttons = [
            [KeyboardButton("RightHalf"), KeyboardButton("LeftHalf")],
            [KeyboardButton("UpperHalf"), KeyboardButton("LowerHalf")],
            [KeyboardButton("RightThird"), KeyboardButton("LeftThird")],
            [KeyboardButton("UpperThird"), KeyboardButton("LowerThird")],
        ]
        file_msg.reply_text(
            text=Text,
            reply_markup=ReplyKeyboardMarkup(Buttons, resize_keyboard=True),
            reply_to_message_id=file_msg.id,
        )

    elif Method == 'Change':
        key = f'{User_Id}_{file_msg.id}'
        callback_dict[key] = CallbackQuery.data.strip()
        CallbackQuery.message.delete()
        Buttons = [[KeyboardButton("Ch-Ranges"), KeyboardButton("Ch-Full Vid")]]
        file_msg.reply_text(
            text='اختر نمط تغيير الصوت',
            reply_markup=ReplyKeyboardMarkup(Buttons, resize_keyboard=True),
            reply_to_message_id=file_msg.id,
        )

    elif Method in ['Blur', 'Amplify', 'Speeden', 'Slowen', 'Compress', 'Convert']:
        if len(Callback_List) > 2:
            if Method == 'Blur':
                if file_msg and (file_msg.video or get_name(file_msg).lower().endswith(Video_Forms)):
                    key = f'{User_Id}_{file_msg.id}'
                    callback_dict[key] = CallbackQuery.data.strip()
                    CallbackQuery.message.delete()
                    Buttons = [[KeyboardButton("Ranges"), KeyboardButton("Full Vid")]]
                    file_msg.reply_text(
                        text='اختر نمط البلور',
                        reply_markup=ReplyKeyboardMarkup(Buttons, resize_keyboard=True),
                        reply_to_message_id=file_msg.id,
                    )
            elif Method == 'Convert' and Callback_List[-1] == '2mp4':
                if file_msg and (file_msg.video or get_name(file_msg).lower().endswith('.mp4')):
                    CallbackQuery.edit_message_text("الملف بالفعل بالصيغة المطلوبة ☕")
                else:
                    Callback_Add(CallbackQuery)
            else:
                Callback_Add(CallbackQuery)
        else:
            if Method == 'Convert':
                if file_msg and (
                    file_msg.audio or file_msg.voice or get_name(file_msg).lower().endswith(Audio_Forms)
                ):
                    Callback_Add(CallbackQuery)
                    return
                Buttons = Vid_Cov_Ops
            elif Method == 'Compress':
                fname = get_name(file_msg).lower() if file_msg else ''
                if fname.endswith('pdf'):
                    Callback_Add(CallbackQuery)
                    return
                elif file_msg and (file_msg.audio or file_msg.voice or fname.endswith(Audio_Forms)):
                    Buttons = Aud_Comp_Buttons
                else:
                    CallbackQuery.edit_message_text("ضغط الفيديو غير متاح في هذا البوت 🌿")
                    return
            elif Method == 'Blur':
                Buttons = Photo_Blur_buttons
            elif Method == 'Amplify':
                Buttons = Amplify_Buttons
            elif Method == 'Speeden':
                Buttons = Speed_Buttons
            elif Method == 'Slowen':
                Buttons = Slow_Buttons

            CHOOSE_UR_BUTTONS = [
                [InlineKeyboardButton(m[0], callback_data=f"{CallbackQuery.data}_{m[1]}")]
                for m in Buttons
            ]
            CallbackQuery.edit_message_text(text="اختر ما تريد ", reply_markup=InlineKeyboardMarkup(CHOOSE_UR_BUTTONS))

    elif Method in ['Trans', 'TTS']:
        if len(Callback_List) == 5 and Method == "TTS":
            Callback_Add(CallbackQuery)
        elif len(Callback_List) == 4:
            if Method == "Trans":
                Callback_Add(CallbackQuery)
            elif Method == "TTS":
                voices = asyncio.run(edge_tts.list_voices())
                male_shortnames = [v["ShortName"] for v in voices if v.get("Gender") == "Male"]
                target_prefix = f"{Callback_List[-2]}-{Callback_List[-1]}-"
                voice_names = sorted([v.split("-")[-1] for v in male_shortnames if v.startswith(target_prefix)])
                LANGS_BUTTONS = [
                    [InlineKeyboardButton(m, callback_data=f"{CallbackQuery.data}_{m}")]
                    for m in voice_names
                ]
                CallbackQuery.edit_message_text(text="اختر المؤدي", reply_markup=InlineKeyboardMarkup(LANGS_BUTTONS))
        elif len(Callback_List) == 3:
            if Method == 'Trans':
                word = 'النموذج'
                Lang_Mods = list(LANGS_Modules)
                if str(User_Id) in Admins and Gemini_Model_Op[0] not in Lang_Mods:
                    Lang_Mods.append(Gemini_Model_Op[0])
            else:
                word = 'اللهجة'
                lang = Callback_List[-1]
                voices = asyncio.run(edge_tts.list_voices())
                male_shortnames = [v["ShortName"] for v in voices if v.get("Gender") == "Male"]
                Lang_Mods = sorted(list(set(name.split("-")[1] for name in male_shortnames if name.lower().startswith(f"{lang}-"))))
            Rom_Num = max(1, int(len(Lang_Mods) / 3))
            LANGS_BUTTONS = []
            for idx, Mod in enumerate(Lang_Mods):
                j = Mod[1] if Method == 'Trans' else Mod
                k = Mod[0] if Method == 'Trans' else Mod
                Data = f"{CallbackQuery.data}_{j}"
                if idx > Rom_Num - 1:
                    LANGS_BUTTONS[idx % Rom_Num].append(InlineKeyboardButton(k, callback_data=Data))
                else:
                    LANGS_BUTTONS.append([InlineKeyboardButton(k, callback_data=Data)])
            CallbackQuery.edit_message_text(text=f"اختر {word} ", reply_markup=InlineKeyboardMarkup(LANGS_BUTTONS))
        elif len(Callback_List) == 2 and Method == 'Trans':
            langs = g_langs
            Rom_Num = max(1, int(len(langs) / 3))
            Buttons = []
            for idx, lang in enumerate(langs):
                lang_sym = lang.split('|')[-1].strip()
                Data = f"{Method}_{Msg_Id}_{lang_sym}"
                label = lang.split('|')[0]
                if idx > Rom_Num - 1:
                    Buttons[idx % Rom_Num].append(InlineKeyboardButton(label, callback_data=Data))
                else:
                    Buttons.append([InlineKeyboardButton(label, callback_data=Data)])
            try:
                CallbackQuery.edit_message_text(text="اختر اللغة المراد الترجمة إليها", reply_markup=InlineKeyboardMarkup(Buttons))
            except Exception:
                pass

    elif Method in ('Trim', 'Renm', 'Frag'):
        bot.delete_messages(User_Id, CallbackQuery.message.id)
        if User_Id not in Callback_D:
            Callback_D[User_Id] = {"Trim": False, "Renm": False, "Frag": False}
        Callback_D[User_Id][Method] = True
        if Method == 'Renm':
            Text = Renm_msg
        elif Method == 'Frag':
            Text = "الآن أرسل عدد الدقائق لكل قطعة صوتية"
        else:
            fname = get_name(file_msg).lower() if file_msg else ''
            if fname.endswith('pdf'):
                Text = Pdf_Trim_Msg
            elif fname.endswith('txt'):
                Text = Txt_Trim_Msg
            else:
                Text = Media_Trim_Msg
        file_msg.reply_text(Text, reply_markup=ForceReply(True), reply_to_message_id=file_msg.id)

    elif Method in ('Ocr', '2Pdf', 'Det', 'Ex', 'Marg', 'Unlock', 'Silence'):
        try:
            replied = CallbackQuery.edit_message_text(f"تمت الإضافة للصف  \n\n ترتيبك هو {len(Quee) + 1} ☕ ")
        except Exception:
            replied = file_msg.reply(f"تمت الإضافة للصف  \n\n ترتيبك هو {len(Quee) + 1} ☕ ")
        File_Id = Callback_List[-1]
        Item = f"{Method}_{File_Id}_{replied.id}_{User_Id}"
        Item_add(Item)


##################################

@bot.on_message(filters.private & filters.reply)
def refunc(client, message):
    if message.reply_to_message and message.reply_to_message.reply_markup and isinstance(message.reply_to_message.reply_markup, ForceReply):
        User_Id = message.from_user.id
        Msg_Text = message.text or ''
        reply_msg = message.reply_to_message
        file_id = reply_msg.reply_to_message_id
        file_msg = Get_Msg(bot, User_Id, file_id)
        try:
            message.delete()
        except Exception:
            pass
        try:
            reply_msg.delete()
        except Exception:
            pass

        user_state = Callback_D.get(User_Id, {})
        if user_state.get("Frag"):
            Process = 'Frag'
            Text = Msg_Text.strip()
        elif user_state.get("Renm"):
            Process = 'Renm'
            Text = Msg_Text.replace(' ', '|')
        elif user_state.get("Trim"):
            Process = 'Trim'
            Text = Msg_Text.strip().replace(' ', '|')
        else:
            return

        Callback_D[User_Id][Process] = False
        Quee = MUB_Db.Grap_Values("Tasks", "MainQ")
        replied = file_msg.reply(f"تمت الإضافة للصف  \n\n ترتيبك هو {len(Quee) + 1} ☕ ", reply_to_message_id=int(file_id))
        Item = f"{Process}_{file_id}_{Text}_{replied.id}_{User_Id}"
        Item_add(Item)


@bot.on_message(filters.private & filters.incoming & filters.text)
def handle_text_message(client, message):
    User_Id = message.from_user.id
    Trans_Key = f'Trans_{User_Id}'
    TTS_Key = f'TTS_{User_Id}'

    if Trans_Key in Merge_Quee:
        Universal_Concat(message, Merge_Quee, Trans_Key)
        return
    if TTS_Key in Merge_Quee:
        Universal_Concat(message, Merge_Quee, TTS_Key)
        return

    matched_key = next((k for k in callback_dict if k.startswith(f"{User_Id}_")), None)
    if not matched_key:
        return

    key = matched_key
    CallbackList = callback_dict[key].split('_')
    process = CallbackList[0]
    file_id = CallbackList[1]

    if process == 'Blur':
        if key not in Blur_Dict:
            Blur_Dict[key] = {
                'isfull': True, 'MainBlur': '',
                'RightHalf': '', 'LeftHalf': '', 'UpperHalf': '', 'LowerHalf': '',
                'RightThird': '', 'LeftThird': '', 'MiddleVThird': '',
                'UpperThird': '', 'LowerThird': '', 'MiddleHThird': '',
                'RightThirdLeft': '', 'LeftThirdLeft': '', 'UpperThirdLeft': '', 'LowerThirdLeft': '',
                'FullFrame': '',
                'RightHalfK': False, 'LeftHalfK': False, 'UpperHalfK': False, 'LowerHalfK': False,
                'RightThirdK': False, 'LeftThirdK': False, 'UpperThirdK': False, 'LowerThirdK': False,
                'RightThirdLeftK': False, 'LeftThirdLeftK': False, 'UpperThirdLeftK': False, 'LowerThirdLeftK': False,
                'MiddleHThirdK': False, 'MiddleVThirdK': False, 'FullFrameK': False,
            }

        blur_regions = [
            'RightHalf', 'LeftHalf', 'UpperHalf', 'LowerHalf',
            'RightThird', 'LeftThird', 'UpperThird', 'LowerThird',
            'RightThirdLeft', 'LeftThirdLeft', 'UpperThirdLeft', 'LowerThirdLeft',
            'FullFrame', 'MiddleVThird', 'MiddleHThird',
        ]
        active_region = next((r for r in blur_regions if Blur_Dict[key][r + 'K']), None)
        if active_region:
            Blur_Dict[key][active_region] = message.text
            Blur_Dict[key][active_region + 'K'] = False
            message.reply('تم التلقيم')
            return

        if message.text in ['Full Vid', 'Ranges']:
            if message.text == 'Full Vid':
                Text = 'اختر نمط البلور'
            else:
                Blur_Dict[key]['isfull'] = False
                Text = 'اختر المدى مع ما يناسب '
            Buttons = [
                [KeyboardButton("FullFrame")],
                [KeyboardButton("RightHalf"), KeyboardButton("LeftHalf")],
                [KeyboardButton("UpperHalf"), KeyboardButton("LowerHalf")],
                [KeyboardButton("RightThird"), KeyboardButton("LeftThird")],
                [KeyboardButton("UpperThird"), KeyboardButton("LowerThird")],
                [KeyboardButton("MiddleVThird"), KeyboardButton("MiddleHThird")],
                [KeyboardButton("RightThirdLeft"), KeyboardButton("LeftThirdLeft")],
                [KeyboardButton("UpperThirdLeft"), KeyboardButton("LowerThirdLeft")],
            ]
            if message.text == 'Ranges':
                Buttons.append([KeyboardButton("✔️")])
            message.reply_text(
                text=Text,
                reply_markup=ReplyKeyboardMarkup(Buttons, resize_keyboard=True),
                reply_to_message_id=int(file_id),
            )
        elif message.text in blur_regions:
            if Blur_Dict[key]['isfull']:
                Blur_Dict[key]['MainBlur'] = message.text
                Item = callback_dict.pop(key)
                Quee = MUB_Db.Grap_Values("Tasks", "MainQ")
                replied = message.reply(
                    f"تمت الإضافة للصف  \n\n ترتيبك هو {len(Quee) + 1} ☕ ",
                    reply_markup=ReplyKeyboardRemove(),
                    reply_to_message_id=int(file_id),
                )
                Item_add(f"{Item}_{replied.id}_{User_Id}")
            else:
                Text = (
                    f"الآن أرسل نطاقات الـ {message.text} بهذه الصورة\n"
                    f"hh:mm:ss-hh:mm:ss\n"
                    f"ويمكنك إرسال أكثر من مدى بهذه الصورة بترك مسافة بين كل مدى\n"
                    f"hh:mm:ss-hh:mm:ss hh:mm:ss-hh:mm:ss"
                )
                Blur_Dict[key][message.text + 'K'] = True
                message.reply(Text)
        elif message.text == '✔️':
            Item = callback_dict.pop(key)
            Quee = MUB_Db.Grap_Values("Tasks", "MainQ")
            replied = message.reply(
                f"تمت الإضافة للصف  \n\n ترتيبك هو {len(Quee) + 1} ☕ ",
                reply_markup=ReplyKeyboardRemove(),
                reply_to_message_id=int(file_id),
            )
            Item_add(f"{Item}_{replied.id}_{User_Id}")

    elif process == 'Crop':
        Crop_Mode = message.text
        Item = callback_dict.pop(key)
        Quee = MUB_Db.Grap_Values("Tasks", "MainQ")
        replied = message.reply(
            f"تمت الإضافة للصف  \n\n ترتيبك هو {len(Quee) + 1} ☕ ",
            reply_markup=ReplyKeyboardRemove(),
            reply_to_message_id=int(file_id),
        )
        Item_add(f"{Item}_{Crop_Mode}_{replied.id}_{User_Id}")

    elif process == 'Change':
        if message.text == 'Ch-Full Vid':
            Item = callback_dict.pop(key)
            Quee = MUB_Db.Grap_Values("Tasks", "MainQ")
            replied = message.reply(
                f"تمت الإضافة للصف  \n\n ترتيبك هو {len(Quee) + 1} ☕ ",
                reply_markup=ReplyKeyboardRemove(),
                reply_to_message_id=int(file_id),
            )
            Item_add(f"{Item}_full_{replied.id}_{User_Id}")
        elif message.text == 'Ch-Ranges':
            message.reply(
                "الآن أرسل نطاقات تغيير الصوت بهذه الصورة\n"
                "hh:mm:ss-hh:mm:ss\n"
                "ويمكنك إرسال أكثر من مدى بهذه الصورة بترك مسافة بين كل مدى\n"
                "hh:mm:ss-hh:mm:ss hh:mm:ss-hh:mm:ss"
            )
        else:
            Change_Mode = message.text.replace(' ', '=')
            Item = callback_dict.pop(key)
            Quee = MUB_Db.Grap_Values("Tasks", "MainQ")
            replied = message.reply(
                f"تمت الإضافة للصف  \n\n ترتيبك هو {len(Quee) + 1} ☕ ",
                reply_markup=ReplyKeyboardRemove(),
                reply_to_message_id=int(file_id),
            )
            Item_add(f"{Item}_{Change_Mode}_{replied.id}_{User_Id}")


def main():
    try:
        bot.start()
        print("✅ Bot is ONLINE!")
        Multi_loop()
        idle()
    finally:
        if bot.is_connected:
            bot.stop()


if __name__ == '__main__':
    main()