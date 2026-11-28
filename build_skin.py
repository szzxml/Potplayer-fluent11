from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import zipfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'Fluent11-source'
OUT.mkdir(exist_ok=True)
SCALE = 4
COLORS = {
    'panel': '#f3f4f7', 'canvas': '#fafbfc', 'text': '#252831',
    'muted': '#727985', 'accent': '#4263eb', 'hover': '#e5e8f0',
    'pressed': '#d8deed', 'line': '#dde1e9', 'selected': '#e2e9ff',
    'white': '#ffffff',
}
atlas = Image.new('RGBA', (768, 2048), (0, 0, 0, 0))
pen = ImageDraw.Draw(atlas)
for i, value in enumerate(COLORS.values()):
    pen.rectangle((i * 8, 0, i * 8 + 7, 7), fill=value)
pen.rectangle((0, 32, 31, 63), fill=COLORS['panel'])
pen.rectangle((32, 32, 63, 63), fill=COLORS['canvas'])
pen.rectangle((64, 32, 95, 63), fill=COLORS['line'])


def album_icon_tile(name, state):
    im = Image.new('RGBA', (16 * SCALE, 16 * SCALE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    ink = COLORS['text'] if state != 3 else '#a5aab5'
    if state in (1, 2):
        draw.rounded_rectangle((0, 0, 16 * SCALE - 1, 16 * SCALE - 1), radius=3 * SCALE,
                               fill=COLORS['hover' if state == 1 else 'pressed'])
    font = ImageFont.truetype('C:/Windows/Fonts/SegoeIcons.ttf', 12 * SCALE)
    draw.text((8 * SCALE, 8 * SCALE), chr(GLYPHS[name]), font=font, fill=ink, anchor='mm')
    return im.resize((16, 16), Image.Resampling.LANCZOS)


GLYPHS = {
    'play': 0xF5B0, 'pause': 0xE769, 'previous': 0xE892, 'next': 0xE893,
    'stop': 0xE71A, 'folder': 0xE8B7, 'volume': 0xE767, 'mute': 0xE74F,
    'list': 0xE8FD, 'settings': 0xE713, 'full': 0xE740, 'min': 0xE921,
    'max': 0xE922, 'restore': 0xE923, 'close': 0xE8BB, 'menu': 0xE712,
    'add': 0xE710, 'remove': 0xE738,
}
backgrounds = Image.new('RGBA', (224, 136), (0, 0, 0, 0))
for style, size, y in (('regular', 40, 0), ('primary', 56, 40), ('close', 40, 96)):
    for state in range(4):
        tile = Image.new('RGBA', (size * SCALE, size * SCALE), (0, 0, 0, 0))
        draw = ImageDraw.Draw(tile)
        if style != 'primary' and state in (1, 2):
            color = '#c42b1c' if style == 'close' else COLORS['hover' if state == 1 else 'pressed']
            bounds = (2 * SCALE, 2 * SCALE, (size - 2) * SCALE - 1, (size - 2) * SCALE - 1)
            draw.rounded_rectangle(bounds, radius=7 * SCALE, fill=color)
        backgrounds.alpha_composite(tile.resize((size, size), Image.Resampling.LANCZOS), (state * size, y))
backgrounds.save(OUT / 'Controls.png')

# Compensate the native alpha-mask tint to match the canvas.
cover_mask = Image.new('RGBA', (104 * SCALE, 104 * SCALE), '#fdfefe')
ImageDraw.Draw(cover_mask).ellipse((0, 0, 104 * SCALE - 1, 104 * SCALE - 1), fill=(0, 0, 0, 0))
cover_mask.resize((104, 104), Image.Resampling.LANCZOS).save(OUT / 'CoverMask.png')

equalizer_atlas = Image.new('RGBA', (448 * SCALE, 176 * SCALE), (0, 0, 0, 0))
eq_pen = ImageDraw.Draw(equalizer_atlas)
for x, color in ((0, COLORS['accent']), (18, COLORS['line'])):
    eq_pen.rounded_rectangle(((x + 7) * SCALE, 8 * SCALE, (x + 11) * SCALE, 112 * SCALE), radius=2 * SCALE, fill=color)
for state in range(4):
    x = 36 + state * 18
    eq_pen.ellipse(((x + 2) * SCALE, 122 * SCALE, (x + 16) * SCALE, 136 * SCALE), fill=COLORS['white'], outline=COLORS['line'], width=SCALE)
    eq_pen.ellipse(((x + 6) * SCALE, 126 * SCALE, (x + 12) * SCALE, 132 * SCALE), fill=COLORS['accent'])
    color = (COLORS['hover'], '#dbe2f7', COLORS['accent'], COLORS['hover'])[state]
    eq_pen.rounded_rectangle((state * 112 * SCALE, 144 * SCALE, (state * 112 + 111) * SCALE, 175 * SCALE), radius=6 * SCALE, fill=color)
equalizer_atlas.resize((448, 176), Image.Resampling.LANCZOS).save(OUT / 'Equalizer.png')

for x, color in ((320, COLORS['accent']), (352, COLORS['line']), (384, '#bac8fa')):
    pen.rounded_rectangle((x, 71, x + 31, 74), radius=2, fill=color)
for state in range(4):
    tile = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    d.ellipse((8, 8, 56, 56), fill='#ffffff', outline='#d8ddea', width=3)
    d.ellipse((18, 18, 46, 46), fill=COLORS['accent'])
    atlas.alpha_composite(tile.resize((16, 16), Image.Resampling.LANCZOS), (448 + state * 16, 64))
for state in range(4):
    x = 320 + state * 96
    pen.rectangle((x, 96, x + 95, 123), fill=COLORS['selected'] if state in (1, 2) else COLORS['canvas'])
    if state == 2:
        pen.rounded_rectangle((x + 28, 120, x + 67, 122), radius=1, fill=COLORS['accent'])
for y, name in ((1344, 'close'), (1392, 'previous'), (1416, 'next'), (1440, 'menu')):
    for state in range(4):
        atlas.alpha_composite(album_icon_tile(name, state), (320 + state * 16, y))
atlas.save(OUT / 'Fluent.png')

logo = Image.new('RGB', (600 * 2, 300 * 2), '#000000')
d = ImageDraw.Draw(logo)
d.rounded_rectangle((528, 44, 672, 188), radius=44, fill='#e5ebff')
d.rounded_rectangle((546, 58, 654, 172), radius=34, fill='#4263eb')
d.polygon([(582, 90), (625, 115), (582, 141)], fill='#ffffff')
font = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 46)
small = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 24)
d.text((600, 234), 'Fluent 11', font=font, fill='#eff3ff', anchor='mm')
d.text((600, 304), '拖入视频或音乐，开始播放', font=small, fill='#aab3c5', anchor='mm')
d.text((600, 354), 'Ctrl + O  打开文件', font=small, fill='#7c879c', anchor='mm')
logo.resize((600, 300), Image.Resampling.LANCZOS).save(OUT / 'Logo.png')


def button(icon, cmd, left, top, tooltip, **attrs):
    primary = icon in ('play', 'pause')
    size = 56 if primary else 40
    image_top = 40 if primary else 96 if icon == 'close' else 0
    font_size = 24 if primary else 12 if icon in ('min', 'max', 'restore', 'close') else 20
    ink = '0xffffff' if primary else '0x312825'
    active_ink = '0xffffff' if primary or icon == 'close' else ink
    values = dict(Tooltip=tooltip, CmdID=cmd, Left=left, Top=top, Width=size, Height=size,
                  Image='Controls.png', ImageLeft=0, ImageTop=image_top, Cursor='Hand', **attrs)
    circle = ('<Label Text="&#xEA3B;" FontName="Segoe Fluent Icons" FontSize="54" '
              'HoriAlignment="1" VertAlignment="1" TextColor="0xeb6342" '
              'OverTextColor="0xfa7655" PushTextColor="0xcf5536" DimTextColor="0xefc1b5"/>') if primary else ''
    glyph = (f'<Label Text="&#x{GLYPHS[icon]:X};" FontName="Segoe Fluent Icons" FontSize="{font_size}" '
             f'HoriAlignment="1" VertAlignment="1" TextColor="{ink}" '
             f'OverTextColor="{active_ink}" PushTextColor="{active_ink}" DimTextColor="0xb5aaa5"/>')
    return '<Button ' + ' '.join(f'{k}="{v}"' for k, v in values.items()) + '>' + circle + glyph + '</Button>'


def label(text, left, top, width, cmd=None, size=13, color='text', **extra):
    i = list(COLORS).index(color)
    rgb = COLORS[color].lstrip('#')
    text_color = '0x' + rgb[4:6] + rgb[2:4] + rgb[0:2]
    values = dict(Left=left, Top=top, Width=width, Height=22, FontName='Microsoft YaHei UI',
                  FontSize=size, TextColor=text_color, VertAlignment=1, **extra)
    values['CmdID' if cmd else 'Text'] = cmd or text
    return '<Label ' + ' '.join(f'{k}="{v}"' for k, v in values.items()) + '/>'


PANEL = 'ImageLeft="0" ImageTop="32" ImageWidth="32" ImageHeight="32" LeftMargin="1" RightMargin="1" TopMargin="1" BottomMargin="1"'
CANVAS = 'ImageLeft="32" ImageTop="32" ImageWidth="32" ImageHeight="32" LeftMargin="1" RightMargin="1" TopMargin="1" BottomMargin="1"'
LINE = 'ImageLeft="64" ImageTop="32" ImageWidth="32" ImageHeight="1" LeftMargin="1" RightMargin="1"'
logo_xml = f'''<Logo>
  <Static Align="Client" State="CMD_DEFAULT_LOGO" {CANVAS}>
    <Image Image="Logo.png" AlphaMode="1" Align="Client" ImageWidth="600" ImageHeight="300" IsLogo="1" LogoType="0"/>
  </Static>
  <Static Align="Client" State="CMD_LOADING_LOGO" {CANVAS}>
    {label('', 20, 20, -20, 'CMD_LOADING_MESSAGE', color='muted')}
  </Static>
</Logo>'''
panel_toggle = '''#if<SkinStyle==AudioPanelHidden>
  <Button Tooltip="显示封面、歌词和频谱" CmdID="CMD_SET_SKIN_STYLE" SkinStyle="AudioPanelHidden" Left="-220" Top="12" Width="84" Height="24" ImageLeft="0" ImageTop="256" Cursor="Hand">
    <Label Text="显示面板" FontName="Microsoft YaHei UI" FontSize="12" HoriAlignment="1" VertAlignment="1" TextColor="0xeb6342"/>
  </Button>
#endif'''


def header(audio=False):
    return f'''<Static Align="Top" Height="48" {PANEL} IsTitleBar="1">
  {button('menu', 'CMD_MAIN_MENU', 8, 4, '主菜单')}
  {label('PotPlayer', 56, 13, 112, size=14)}
  {label('', 176, 13, -228 if audio else -144, 'CMD_TITLE_MESSAGE', size=12, color='muted', UsingScroll=1)}
{panel_toggle if audio else ''}
  {button('min', 'CMD_MIN_WINDOW', -124, 4, '最小化')}
  {button('max', 'CMD_MAX_WINDOW', -84, 4, '最大化')}
  {button('restore', 'CMD_RESTORE_WINDOW', -84, 4, '还原')}
  {button('close', 'ID_APP_EXIT', -44, 4, '关闭')}
</Static>'''


slider_attrs = 'ImageLeft="320" ImageTop="64" ImageWidth="32" ImageHeight="16" BackImageLeft="352" BackImageTop="64" AltImageLeft="384" AltImageTop="64" ThumbImageLeft="448" ThumbImageTop="64" ThumbWidth="16" ThumbHeight="16" LeftMargin="8" RightMargin="8" Cursor="Hand"'
bottom = f'''<Static Align="Bottom" Height="116" {PANEL}>
  <Static Align="Top" Height="1" {LINE}/>
  <Slider CmdID="CMD_TIMEBAR_CTRL" Left="22" Top="10" Width="-22" Height="16" {slider_attrs}/>
  {label('00:00', 26, 29, 80, 'CMD_CURRENTTIME_MIN_MESSAGE', size=12, color='muted')}
  {label('00:00', -110, 29, 84, 'CMD_TOTALTIME_MIN_MESSAGE', size=12, color='muted', HoriAlignment=2)}
  {button('folder', 'ID_OPEN_FILE', 18, 62, '打开文件 (Ctrl+O)')}
  {button('volume', 'ID_AUDIO_MUTE', 62, 62, '静音', AutoVisible=-1)}
  {button('mute', 'ID_AUDIO_MUTE', 62, 62, '取消静音', AutoVisible=1)}
  <Slider CmdID="CMD_VOLUME_CTRL" Tooltip="音量" Left="108" Top="74" Width="80" Height="16" {slider_attrs}/>
  <Static Width="160" Height="56" HoriCenter="1" Top="54" {PANEL}>
    {button('previous', 'ID_PROCESS_PREV', 0, 8, '上一个 / 右键后退5秒', AltCmdID='ID_PLAYBACK_5SEC_BACK')}
    {button('play', 'CMD_MEDIA_PLAY', 52, 0, '播放 (空格)')}
    {button('pause', 'CMD_MEDIA_PAUSE', 52, 0, '暂停 (空格)')}
    {button('next', 'ID_PROCESS_NEXT', 120, 8, '下一个 / 右键前进5秒', AltCmdID='ID_PLAYBACK_5SEC_FORW')}
  </Static>
  {button('settings', 'ID_OPTION_WINDOW', -146, 62, '设置 (F5)')}
  {button('list', 'ID_PLAYLIST_WINDOW', -102, 62, '播放列表 (F6)')}
  {button('full', 'CMD_FULL_WINDOW', -58, 62, '全屏 (Enter)')}
</Static>'''


audio_panel = f'''<Static Align="Bottom" Height="148" {CANVAS}>
  <Static Align="Top" Height="1" {LINE}/>
  <Static Left="20" Top="20" Width="104" Height="104" {CANVAS}>
    <Label Text="&#xE8D6;" FontName="Segoe Fluent Icons" FontSize="40" HoriAlignment="1" VertAlignment="1" TextColor="0x857972"/>
    <Image CmdID="CMD_COVER_IMAGE" Enabled="1" Align="Client"/>
    <Image Image="CoverMask.png" AlphaMode="1" Align="Client" ImageLeft="0" ImageTop="0" ImageWidth="104" ImageHeight="104"/>
  </Static>
  {label('', 144, 16, -224, 'CMD_TITLE_MESSAGE', size=14, UsingScroll=1)}
  {label('', 144, 46, -20, 'CMD_CAPTION_MESSAGE', size=14, color='accent', UsingScroll=1)}
  <Visual Left="144" Top="86" Width="-20" Height="42" BarWidth="3" BarDistance="2" LineDistance="1" LineHeight="1" BarStartColorX="32" BarStartColorY="4" BarEndColorX="32" BarEndColorY="4" OscColorX="32" OscColorY="4" RefreshTime="25" PeakHeight="1" PeakColorX="32" PeakColorY="4"/>
  <Button Tooltip="简单均衡器 (F7)" CmdID="ID_CONTROL_BOX_WINDOW" Left="-216" Top="16" Width="64" Height="24" ImageLeft="0" ImageTop="256" Cursor="Hand">
    <Label Text="均衡器" FontName="Microsoft YaHei UI" FontSize="12" HoriAlignment="1" VertAlignment="1" TextColor="0xeb6342"/>
  </Button>
  <Button Tooltip="打开歌词或字幕 (Alt+O)" CmdID="ID_CAPTION_OPEN" Left="-148" Top="16" Width="40" Height="24" ImageLeft="0" ImageTop="256" Cursor="Hand">
    <Label Text="歌词" FontName="Microsoft YaHei UI" FontSize="12" HoriAlignment="1" VertAlignment="1" TextColor="0xeb6342"/>
  </Button>
  <Button Tooltip="封面与可视化画面" CmdID="CMD_POPUPMENU_VISUAL" Left="-104" Top="16" Width="40" Height="24" ImageLeft="0" ImageTop="256" Cursor="Hand">
    <Label Text="画面" FontName="Microsoft YaHei UI" FontSize="12" HoriAlignment="1" VertAlignment="1" TextColor="0xeb6342"/>
  </Button>
  <Button Tooltip="隐藏封面、歌词和频谱" CmdID="CMD_SET_SKIN_STYLE" SkinStyle="AudioPanelHidden" Left="-60" Top="16" Width="40" Height="24" ImageLeft="0" ImageTop="256" Cursor="Hand">
    <Label Text="收起" FontName="Microsoft YaHei UI" FontSize="12" HoriAlignment="1" VertAlignment="1" TextColor="0xeb6342"/>
  </Button>
</Static>'''


eq_bands = []
for index, frequency in enumerate(('60', '170', '310', '600', '1k', '3k', '6k', '12k', '14k', '16k')):
    left = 35 + index * 44
    eq_bands.append(f'''<Slider CmdID="CMD_EQULIZER_{index}" Tooltip="{frequency} Hz" Vert="1" Left="{left}" Top="76" Width="18" Height="120" Image="Equalizer.png" ImageLeft="0" ImageTop="0" ImageWidth="18" ImageHeight="120" BackImageLeft="18" BackImageTop="0" ThumbImageLeft="36" ThumbImageTop="120" ThumbWidth="18" ThumbHeight="18" TopMargin="9" BottomMargin="9" Cursor="Hand"/>
    {label(frequency, left - 13, 202, 44, size=10, color='muted', HoriAlignment=1)}''')
equalizer = f'''<ControlBoxSkinArea Image="Fluent.png" AlphaMode="1" Width="484" Height="286" UseWindowFrame="3">
<Control>
  <Static Align="Top" Height="48" {PANEL} IsTitleBar="1">
    {label('均衡器', 18, 13, 180, size=14)}
    {button('close', 'ID_CONTROL_BOX_WINDOW', -44, 4, '关闭均衡器')}
  </Static>
  <Static Align="Client" {CANVAS}>
    <Button Tooltip="启用或关闭均衡器" CmdID="ID_AUDIO_EQULIZER" DownFlag="1" Left="20" Top="16" Width="112" Height="32" Image="Equalizer.png" ImageLeft="0" ImageTop="144" Cursor="Hand">
      <Label Text="启用均衡器" FontName="Microsoft YaHei UI" FontSize="12" HoriAlignment="1" VertAlignment="1" TextColor="0x312825" PushTextColor="0xffffff"/>
    </Button>
    {label('预设', 154, 21, 44, size=12, color='muted')}
    <Button Tooltip="选择均衡器预设" CmdID="CMD_POPUPMENU_AUDIO_EQULIZER" Left="202" Top="16" Width="260" Height="32" ImageLeft="0" ImageTop="256" Cursor="Hand">
      <Label CmdID="CMD_EQ_PRESET_MESSAGE" FontName="Microsoft YaHei UI" FontSize="12" VertAlignment="1" TextColor="0xeb6342"/>
      <Label Text="&#xE70D;" FontName="Segoe Fluent Icons" FontSize="12" HoriAlignment="2" VertAlignment="1" TextColor="0xeb6342"/>
    </Button>
    <Static Left="20" Top="136" Width="-20" Height="1" {LINE}/>
    {''.join(eq_bands)}
  </Static>
</Control>
</ControlBoxSkinArea>'''


def area(name, frame=False, audio=False):
    overlay = name == 'MainSkinAreaOscInside'
    contents = f'{header(audio)}\n{bottom}' if not frame else ''
    panel = f'#if<SkinStyle!=AudioPanelHidden>\n{audio_panel}\n#endif' if audio and not frame else ''
    window_frame = 0 if overlay else 3
    height_limit = 100 if audio else 300
    return f'''<{name} Image="Fluent.png" AlphaMode="1" UseWindowFrame="{window_frame}" WidthLimit="640" HeightLimit="{height_limit}">
{logo_xml}
<Control>
{contents}
<Static Align="Right" Contain="CMD_PLAYLIST_TOGGLE" Width="1" ConstSize="300"/>
<Static Align="Right" Contain="CMD_PLAYLIST_TOGGLE" Width="4" IsSplitter="1" MinSplitterSizeLT="400" MinSplitterSizeRB="260" {PANEL}/>
{panel}
<Static Align="Client" Contain="CMD_VIDEO_WINDOW"/>
</Control>
</{name}>'''

# A nonzero transparent add sprite suppresses the native text fallback.
playlist = f'''<PlaylistSkinArea Image="Fluent.png" AlphaMode="1" UseWindowFrame="3" WidthLimit="300" HeightLimit="240"
 BkgndColor1X="8" BkgndColor1Y="4" BkgndColor2X="8" BkgndColor2Y="4"
 SelBkgndColorX="64" SelBkgndColorY="4" FrameColorX="56" FrameColorY="4"
 TextColorX="16" TextColorY="4" CurTextColorX="32" CurTextColorY="4" SelTextColorX="32" SelTextColorY="4"
 PlayedTextColorX="24" PlayedTextColorY="4" LineColorX="56" LineColorY="4"
 AlbumTabX="320" AlbumTabY="96" AlbumTabW="96" AlbumTabH="28"
 AlbumTabBtnX="320" AlbumTabBtnY="96" AlbumTabBtnW="96" AlbumTabBtnH="28" AlbumTabBtnMargin="8"
 AlbumTabTextX="24" AlbumTabTextY="4" AlbumTabSelTextX="32" AlbumTabSelTextY="4"
 AlbumTabDelX="320" AlbumTabDelY="1344" AlbumTabDelW="16" AlbumTabDelH="16"
 AlbumTabAddX="0" AlbumTabAddY="256" AlbumTabAddW="1" AlbumTabAddH="1"
 AlbumTabLeftX="320" AlbumTabLeftY="1392" AlbumTabLeftW="16" AlbumTabLeftH="16"
 AlbumTabRightX="320" AlbumTabRightY="1416" AlbumTabRightW="16" AlbumTabRightH="16"
 AlbumTabPopupX="320" AlbumTabPopupY="1440" AlbumTabPopupW="16" AlbumTabPopupH="16"
 AlbumTabFontName="Microsoft YaHei UI" AlbumTabFontSize="10" AlbumTabFontBold="0"
 LeftMargin="8" RightMargin="8" TopMargin="4" BottomMargin="4">
<Control>
  <Static Align="Top" Height="48" {PANEL} IsTitleBar="1">
    {label('播放列表', 18, 13, 150, size=14)}
    {button('close', 'ID_PLAYLIST_WINDOW', -44, 4, '关闭列表')}
  </Static>
  <Static Align="Client" Contain="CMD_PLAYLIST_HOLDER" {CANVAS}>
    <Static Align="Bottom" Height="52" {PANEL}>
      {button('add', 'CMD_PLAYLIST_ADD', 10, 6, '添加到播放列表')}
      {button('remove', 'CMD_PLAYLIST_DEL', 54, 6, '从列表移除')}
      {label('', -164, 17, 148, 'CMD_PLAYLIST_TOTAL_TIME_MESSAGE', size=12, color='muted', HoriAlignment=2)}
    </Static>
    <Static Align="Right" Width="28" {CANVAS}>
      <Button Tooltip="新建专辑" CmdID="ID_PLAYLIST_ALBUM_NEW" Left="0" Top="0" Width="28" Height="28" ImageLeft="0" ImageTop="256" Cursor="Hand">
        <Label Text="+" FontName="Segoe UI" FontSize="20" OffsetTop="-3" HoriAlignment="1" VertAlignment="1" TextColor="0x312825" OverTextColor="0xeb6342" PushTextColor="0xcf5536"/>
      </Button>
    </Static>
    <Static Align="Client" Contain="CMD_PLAY_LIST_ALBUM_TAB"/>
  </Static>
</Control>
</PlaylistSkinArea>'''
for audio, filename in ((False, 'VideoSkin.xml'), (True, 'AudioSkin.xml')):
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<Skin Version="1.0" MinorVersion="1000">\n'
    xml += '<ExcludeColorThemeArea Name="Fluent.png" Left="0" Top="0" Width="768" Height="2048"/>\n'
    xml += '<ExcludeColorThemeArea Name="Controls.png" Left="0" Top="0" Width="224" Height="136"/>\n'
    xml += '<ExcludeColorThemeArea Name="Equalizer.png" Left="0" Top="0" Width="448" Height="176"/>\n'
    if audio:
        xml += '<ExcludeColorThemeArea Name="CoverMask.png" Left="0" Top="0" Width="104" Height="104"/>\n'
    xml += '\n'.join([area('MainSkinArea', audio=audio), area('MainSkinAreaOscFrame', True, audio=audio), area('MainSkinAreaOscInside', audio=audio), playlist, equalizer])
    xml += '\n</Skin>\n'
    for hidden in (False, True):
        enabled = True
        resolved = []
        for line in xml.splitlines():
            if line == '#if<SkinStyle==AudioPanelHidden>':
                enabled = hidden
            elif line == '#if<SkinStyle!=AudioPanelHidden>':
                enabled = not hidden
            elif line == '#endif':
                enabled = True
            elif enabled:
                resolved.append(line)
        ET.fromstring('\n'.join(resolved))
    (OUT / filename).write_text(xml, encoding='utf-8-sig')
for name in ('DvdSkin.xml', 'WdmSkin.xml'):
    (OUT / name).write_text('#include<VideoSkin.xml>\n', encoding='utf-8-sig')
(OUT / 'Title.txt').write_text('Fluent 11\nOriginal Windows 11-inspired light skin for PotPlayer.\n', encoding='utf-8-sig')
with zipfile.ZipFile(ROOT / 'Fluent 11.dsf', 'w', zipfile.ZIP_DEFLATED) as archive:
    for path in sorted(OUT.iterdir()):
        archive.write(path, path.name)
with zipfile.ZipFile(ROOT / 'Fluent 11.dsf') as archive:
    assert archive.testzip() is None
    assert {'VideoSkin.xml', 'AudioSkin.xml', 'Fluent.png', 'Controls.png', 'Logo.png', 'CoverMask.png', 'Equalizer.png'} <= set(archive.namelist())
print(f'Built {ROOT / "Fluent 11.dsf"}')
print(f'{len(xml)} XML characters, {len(GLYPHS)} vector font icons')
