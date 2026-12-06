import sys, os, shutil, tempfile, ctypes
from pathlib import Path
from PySide6.QtCore import Qt, QThread, Signal, QPoint
from PySide6.QtGui import QColor, QPainter, QLinearGradient, QRadialGradient, QFont
from PySide6.QtWidgets import (QApplication, QWidget, QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit, QComboBox, QSpinBox, QTextEdit, QFileDialog, QMessageBox, QStackedWidget, QProgressBar, QSizeGrip)
import analyzer, patcher_core
BASE=Path(getattr(sys,'_MEIPASS',Path(__file__).parent))
os.environ['PATH']=str(BASE)+os.pathsep+os.environ.get('PATH','')
patcher_core._PATCHER_CONFIG=patcher_core._builtin_patcher_defaults()

class Worker(QThread):
 result=Signal(object); failed=Signal(str); progress=Signal(int)
 def __init__(self,fn): super().__init__(); self.fn=fn
 def run(self):
  try:self.result.emit(self.fn(self.progress.emit))
  except Exception as e:self.failed.emit(str(e))

class GlassApp(QWidget):
 def __init__(self):
  super().__init__(); self.setWindowTitle('TikUtils Studio'); self.setWindowFlags(Qt.FramelessWindowHint|Qt.Window); self.setAttribute(Qt.WA_TranslucentBackground); self.setMinimumSize(930,690); self.resize(1180,790); self.info=None; self.worker=None; self.drag=None
  self.setStyleSheet('''
 QWidget { color:#f6f7fb; font-family: "Segoe UI"; font-size: 13px; }
 QFrame#glass { background:rgba(40,43,60,135); border:1px solid rgba(255,255,255,48); border-radius:22px; }
 QFrame#inner { background:rgba(255,255,255,13); border:1px solid rgba(255,255,255,30); border-radius:16px; }
 QFrame#sidebar { background:rgba(10,13,23,100); border-right:1px solid rgba(255,255,255,32); border-top-left-radius:21px; border-bottom-left-radius:21px; }
 QLabel { background:transparent; border:0; }
 QLabel#muted { color:#b2b8c9; font-size:13px; }
 QLabel#eyebrow { color:#8be9eb; font-size:10px; font-weight:700; letter-spacing:2px; }
 QLabel#hero { font-size:32px; font-weight:700; letter-spacing:-1px; }
 QLabel#section { font-size:17px; font-weight:700; }
 QLabel#field { color:#e4e7f1; font-size:11px; font-weight:700; }
 QPushButton { background:rgba(255,255,255,20); border:1px solid rgba(255,255,255,32); border-radius:12px; padding:11px 17px; font-weight:600; }
 QPushButton:hover { background:rgba(255,255,255,38); border-color:rgba(255,255,255,65); }
 QPushButton:pressed { background:rgba(255,255,255,13); }
 QPushButton#primary { background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #ff4169,stop:1 #f42b5a); border:1px solid #ff6686; color:white; }
 QPushButton#primary:hover { background:#ff5a79; }
 QPushButton#nav { background:transparent; text-align:left; color:#b7bdca; border:1px solid transparent; padding:13px 14px; }
 QPushButton#nav:checked { background:rgba(255,255,255,26); border:1px solid rgba(255,255,255,35); color:white; }
 QPushButton#nav:hover { background:rgba(255,255,255,20); }
 QLineEdit,QComboBox,QSpinBox,QTextEdit { background:rgba(9,12,22,105); border:1px solid rgba(255,255,255,40); border-radius:11px; padding:11px 13px; selection-background-color:#f93863; }
 QLineEdit:focus,QComboBox:focus,QSpinBox:focus,QTextEdit:focus { border:1px solid #6fe4e3; }
 QComboBox QAbstractItemView {background:#242637;color:white;selection-background-color:#d83359;border:1px solid #56596b;}
 QProgressBar { border:0; border-radius:3px; background:rgba(255,255,255,20); max-height:5px; text-align:center; }
 QProgressBar::chunk { background:#59e7e5; border-radius:3px; }
 ''')
  shell=QHBoxLayout(self); shell.setContentsMargins(1,1,1,1); shell.setSpacing(0)
  sidebar=QFrame(); sidebar.setObjectName('sidebar'); sidebar.setFixedWidth(225); side=QVBoxLayout(sidebar); side.setContentsMargins(20,22,20,20); side.setSpacing(12); shell.addWidget(sidebar)
  traffic=QHBoxLayout(); traffic.setSpacing(9)
  for color,tip,cb in [('#ff5f57','Close',self.close),('#febc2e','Minimize',self.showMinimized),('#28c840','Expand / restore',self.toggle_max)]:
   b=QPushButton(); b.setFixedSize(14,14); b.setToolTip(tip); b.setStyleSheet(f'QPushButton {{background:{color}; border:0;border-radius:7px;padding:0;}} QPushButton:hover {{border:2px solid rgba(255,255,255,140);}}'); b.clicked.connect(cb); traffic.addWidget(b)
  traffic.addStretch(); side.addLayout(traffic); side.addSpacing(26)
  logo=QLabel('◈  tikutils'); logo.setStyleSheet('font-size:24px;font-weight:800;letter-spacing:-1px;'); side.addWidget(logo)
  sub=QLabel('CREATOR TOOLKIT'); sub.setObjectName('eyebrow'); side.addWidget(sub); side.addSpacing(26)
  lab=QLabel('WORKSPACE'); lab.setObjectName('eyebrow'); side.addWidget(lab)
  self.patchnav=QPushButton('✦   Patch video'); self.patchnav.setObjectName('nav'); self.patchnav.setCheckable(True); self.patchnav.clicked.connect(lambda:self.switch(0)); side.addWidget(self.patchnav)
  self.analnav=QPushButton('⌕   Analyze & download'); self.analnav.setObjectName('nav'); self.analnav.setCheckable(True); self.analnav.clicked.connect(lambda:self.switch(1)); side.addWidget(self.analnav)
  side.addStretch(); about=QPushButton('ⓘ   About & credits'); about.setObjectName('nav'); about.clicked.connect(self.about); side.addWidget(about); sidebar_note=QLabel('MADE FOR CREATORS\n\nA little more control over\nyour video workflow.'); sidebar_note.setObjectName('muted'); sidebar_note.setWordWrap(True); side.addWidget(sidebar_note)
  main=QWidget(); shell.addWidget(main,1); layout=QVBoxLayout(main); layout.setContentsMargins(36,22,36,22); layout.setSpacing(15)
  top=QHBoxLayout(); caption=QLabel('YOUR CREATIVE SPACE'); caption.setObjectName('eyebrow'); top.addWidget(caption); top.addStretch(); hint=QLabel('✧   VIDEO UTILITIES'); hint.setObjectName('muted'); top.addWidget(hint); layout.addLayout(top)
  self.pages=QStackedWidget(); layout.addWidget(self.pages,1)
  self.build_patch(); self.build_analysis(); self.switch(0)
  foot=QHBoxLayout(); self.state=QLabel('●  Ready when you are'); self.state.setObjectName('muted'); foot.addWidget(self.state); foot.addStretch(); foot.addWidget(QSizeGrip(self)); layout.addLayout(foot)
  self.progress=QProgressBar(); self.progress.setTextVisible(False); self.progress.hide(); layout.addWidget(self.progress)
  self.show(); self.enable_acrylic()
 def about(self):
  box=QMessageBox(self); box.setWindowTitle('About TikUtils Studio')
  box.setTextFormat(Qt.RichText)
  box.setText('<h2>TikUtils Studio</h2><p>An independent Windows frontend based on <a href="https://git.buwryy.net/buwryy/tikutils">TikUtils</a> by buwryme and its <a href="https://git.buwryy.net/buwryy/tiktok-lossless-upload">tiktok-lossless-upload</a> patcher by miles.</p><p>Upstream projects are MIT licensed. This app uses Qt for Python (PySide6); FFmpeg is used for video conversion. See the included LICENSE and THIRD_PARTY_NOTICES.md for attribution and license details.</p><p>Not affiliated with TikTok or its owner. Patching and playback are experimental.</p>')
  box.setStandardButtons(QMessageBox.Ok); box.exec()
 def enable_acrylic(self):
  try:
   class Accent(ctypes.Structure): _fields_=[('state',ctypes.c_int),('flags',ctypes.c_int),('color',ctypes.c_uint),('animation',ctypes.c_int)]
   class Data(ctypes.Structure): _fields_=[('attribute',ctypes.c_int),('data',ctypes.c_void_p),('size',ctypes.c_size_t)]
   accent=Accent(4,2,0xBB21151C,0); data=Data(19,ctypes.addressof(accent),ctypes.sizeof(accent)); ctypes.windll.user32.SetWindowCompositionAttribute(int(self.winId()),ctypes.byref(data))
  except Exception: pass
 def paintEvent(self,event):
  p=QPainter(self); p.setRenderHint(QPainter.Antialiasing)
  rect=self.rect().adjusted(0,0,-1,-1); p.setPen(QColor(255,255,255,55)); p.setBrush(QColor(17,18,30,140)); p.drawRoundedRect(rect,22,22)
  for center,radius,color in [(QPoint(self.width()-200,100),420,QColor(241,55,111,65)),(QPoint(450,self.height()-80),440,QColor(33,226,220,45))]:
   gradient=QRadialGradient(center,radius); gradient.setColorAt(0,color); gradient.setColorAt(1,QColor(15,18,32,0)); p.setPen(Qt.NoPen); p.setBrush(gradient); p.drawRoundedRect(rect,22,22)
 def mousePressEvent(self,e):
  if e.button()==Qt.LeftButton:self.drag=e.globalPosition().toPoint()-self.frameGeometry().topLeft()
 def mouseMoveEvent(self,e):
  if self.drag is not None and e.buttons() & Qt.LeftButton and not self.isMaximized(): self.move(e.globalPosition().toPoint()-self.drag)
 def mouseReleaseEvent(self,e):self.drag=None
 def toggle_max(self): self.showNormal() if self.isMaximized() else self.showMaximized()
 def switch(self,i): self.pages.setCurrentIndex(i); self.patchnav.setChecked(i==0); self.analnav.setChecked(i==1)
 def label(self,text,style=None):
  x=QLabel(text); x.setWordWrap(True)
  if style:x.setObjectName(style)
  return x
 def card(self):
  f=QFrame(); f.setObjectName('glass'); lay=QVBoxLayout(f); lay.setContentsMargins(24,22,24,22); lay.setSpacing(12); return f,lay
 def build_patch(self):
  page=QWidget(); v=QVBoxLayout(page); v.setContentsMargins(0,10,0,0); v.setSpacing(12)
  v.addWidget(self.label('VIDEO PATCHER  /  01','eyebrow')); v.addWidget(self.label('Your video, ready\nfor its next chapter.','hero')); v.addWidget(self.label('Prepare a local video with the upstream TikUtils patching workflow.','muted')); v.addSpacing(5)
  card,c=self.card(); v.addWidget(card)
  c.addWidget(self.label('Choose your video','section')); c.addWidget(self.label('Select an MP4 or another video format to get started.','muted'))
  row=QHBoxLayout(); self.source=QLineEdit(); self.source.setPlaceholderText('Enter a path or browse for a file'); self.source.setAcceptDrops(True); row.addWidget(self.source,1); b=QPushButton('Browse files'); b.clicked.connect(self.browse); row.addWidget(b); c.addLayout(row)
  c.addSpacing(4); c.addWidget(self.label('ENCODE SETTINGS  ·  USED FOR NON-MP4 FILES','field'))
  row=QHBoxLayout(); self.codec=QComboBox(); self.codec.addItems(['h264','h265']); row.addWidget(self.codec,1); self.crf=QSpinBox(); self.crf.setRange(0,51); self.crf.setValue(18); self.crf.setPrefix('CRF  '); row.addWidget(self.crf,1); c.addLayout(row)
  run=QPushButton('Choose output and patch     →'); run.setObjectName('primary'); run.clicked.connect(self.patch); c.addWidget(run)
  strip,sl=self.card(); strip.setObjectName('inner'); sl.setContentsMargins(19,14,19,14); sl.addWidget(self.label('✧  A NOTE ABOUT PATCHING','field')); sl.addWidget(self.label('MP4s are copied without re-encoding. This method is experimental; check playback and audio before uploading.','muted')); v.addWidget(strip); v.addStretch(); self.pages.addWidget(page)
 def build_analysis(self):
  page=QWidget(); v=QVBoxLayout(page); v.setContentsMargins(0,10,0,0); v.setSpacing(12)
  v.addWidget(self.label('VIDEO INSPECTOR  /  02','eyebrow')); v.addWidget(self.label('Get the full picture.','hero')); v.addWidget(self.label('Explore public video details and available streams.','muted'))
  card,c=self.card(); v.addWidget(card,1); c.addWidget(self.label('Start with a link','section')); self.url=QLineEdit(); self.url.setPlaceholderText('https://www.tiktok.com/@creator/video/...'); c.addWidget(self.url)
  row=QHBoxLayout(); b=QPushButton('Analyze video  →'); b.setObjectName('primary'); b.clicked.connect(self.analyze); row.addWidget(b); b=QPushButton('Download stream'); b.clicked.connect(self.download); row.addWidget(b); c.addLayout(row)
  c.addWidget(self.label('AVAILABLE STREAMS','field')); self.stream=QComboBox(); c.addWidget(self.stream); c.addWidget(self.label('VIDEO DETAILS','field')); self.details=QTextEdit(); self.details.setReadOnly(True); self.details.setPlaceholderText('Video details will appear here after analysis.'); c.addWidget(self.details,1); self.pages.addWidget(page)
 def task(self,fn,done,status):
  if self.worker and self.worker.isRunning():return QMessageBox.information(self,'TikUtils','Please wait for the current task to finish.')
  self.state.setText('◌  '+status); self.progress.setValue(0); self.progress.show(); self.worker=Worker(fn); self.worker.progress.connect(self.progress.setValue); self.worker.failed.connect(self.error); self.worker.result.connect(done); self.worker.start()
 def error(self,msg):self.state.setText('●  Something went wrong'); self.progress.hide(); QMessageBox.critical(self,'TikUtils',msg)
 def browse(self):
  path,_=QFileDialog.getOpenFileName(self,'Choose a video','','Video files (*.mp4 *.mov *.mkv *.webm *.avi);;All files (*)')
  if path:self.source.setText(path)
 def patch(self):
  src=self.source.text().strip()
  if not os.path.isfile(src):return QMessageBox.warning(self,'TikUtils','Choose an existing video file first.')
  dest,_=QFileDialog.getSaveFileName(self,'Save patched video',str(Path(src).with_name(Path(src).stem+'_tiktok.mp4')),'MP4 video (*.mp4)')
  if not dest:return
  if os.path.normcase(os.path.abspath(src))==os.path.normcase(os.path.abspath(dest)):return QMessageBox.warning(self,'TikUtils','Choose a different output file.')
  codec=self.codec.currentText(); crf=self.crf.value()
  def run(progress):
   with tempfile.TemporaryDirectory() as d:
    staged=os.path.join(d,'video.mp4'); progress(10)
    if Path(src).suffix.lower()=='.mp4':shutil.copy2(src,staged)
    elif not patcher_core.encode_for_tiktok(src,staged,crf,codec):raise RuntimeError('FFmpeg could not encode this video.')
    progress(50); cfg=patcher_core.get_config({'codec':codec,'crf':crf})
    if not patcher_core.patch_mp4(staged,cfg,src):raise RuntimeError('Patching failed. Try an MP4 with AAC audio.')
    shutil.copy2(staged,dest); progress(100)
   return dest
  def done(path):self.state.setText('●  Patch complete'); self.progress.hide(); QMessageBox.information(self,'TikUtils','Video saved to:\n'+path)
  self.task(run,done,'Preparing your video…')
 def analyze(self):
  url=self.url.text().strip()
  if not url:return QMessageBox.warning(self,'TikUtils','Enter a TikTok video link first.')
  def run(progress):
   data=analyzer.fetch_metadata(url); return data,sorted(data.get('formats',[]),key=analyzer.stream_rank,reverse=True)
  def done(result):
   self.info=result; data,streams=result; self.stream.clear()
   for s in streams:self.stream.addItem(f"{s.get('format_id')}  ·  {s.get('width') or '?'} × {s.get('height') or '?'}  ·  {s.get('vcodec') or '?'}  ·  {s.get('tbr') or 0:.0f} kbps")
   self.details.setPlainText('\n'.join(f"{k.replace('_',' ').title()}: {data.get(k) if data.get(k) is not None else 'Unknown'}" for k in ['description','uploader','channel','duration','view_count','like_count','comment_count','repost_count','bookmark_count','width','height','upload_source','vq_score']))
   self.state.setText(f'●  Found {len(streams)} streams'); self.progress.hide()
  self.task(run,done,'Analyzing video…')
 def download(self):
  if not self.info or self.stream.currentIndex()<0:return QMessageBox.information(self,'TikUtils','Analyze a video and select a stream first.')
  url=self.info[1][self.stream.currentIndex()]['url']; dest,_=QFileDialog.getSaveFileName(self,'Save video','video.mp4','MP4 video (*.mp4)')
  if not dest:return
  def run(progress):analyzer.download_stream(url,dest,lambda value:progress(int(value*100))); return dest
  def done(path):self.state.setText('●  Download complete'); self.progress.hide(); QMessageBox.information(self,'TikUtils','Video saved to:\n'+path)
  self.task(run,done,'Downloading stream…')
if __name__=='__main__':
 app=QApplication(sys.argv); app.setFont(QFont('Segoe UI',10)); window=GlassApp(); sys.exit(app.exec())

