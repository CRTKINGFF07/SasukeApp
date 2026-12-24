from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.checkbox import CheckBox
from kivy.uix.button import Button
from kivy.core.window import Window
from kivy.utils import get_color_from_hex
import json, os, datetime

Window.clearcolor = get_color_from_hex("#07070d")

HABITS = [
 ("WAKE BEFORE 6:30 AM",30),("WORKOUT/MEDITATION",25),("DRINK 3L WATER",31),
 ("HEALTHY EATING",25),("STEPS GOAL 8K+",31),("SLEEP 7-8 HOURS",31),
 ("LIMIT SCREEN",26),("DEVELOPMENT STACK",30),("CS CORE & DATABASES",30),
 ("PROGRAMMING / DSA",25),("SEBI INTERNSHIP",25),("GEN AI COURSE",25),
 ("COMMUNICATION PRACTICE",25),("DAILY PLANNING & REFLECTION",25),
 ("APTITUDE & INTERVIEW PREP",25),
]
SAVE_FILE = "sasuke_data.json"

class Sasuke(BoxLayout):
    def __init__(self, **kw):
        super().__init__(orientation="vertical", padding=12, spacing=10, **kw)
        self.today = datetime.date.today().day
        self.checks = {}
        if os.path.exists(SAVE_FILE):
            try: self.checks = json.load(open(SAVE_FILE))
            except: self.checks = {}

        self.add_widget(Label(text="SASUKE", font_size=38, bold=True,
            color=get_color_from_hex("#b39ddb"), size_hint_y=None, height=55))
        self.summary = Label(text="", font_size=16, bold=True,
            color=get_color_from_hex("#00e676"), size_hint_y=None, height=30)
        self.add_widget(self.summary)

        # Table: Habit | Goal | Day 1..31 | Done | Left
        cols = 1 + 1 + 31 + 2
        grid = GridLayout(cols=cols, spacing=2, size_hint=(None,None))
        grid.bind(minimum_width=grid.setter('width'),
                  minimum_height=grid.setter('height'))

        def head(text, color, width):
            grid.add_widget(Label(text=text, bold=True, font_size=13,
                color=(0,0,0,1), size_hint=(None,None), size=(width,42),
                canvas_before=None))
            # background colour
            lbl = grid.children[0]
            with lbl.canvas.before:
                from kivy.graphics import Color, Rectangle
                Color(*get_color_from_hex(color))
                lbl.rect = Rectangle(pos=lbl.pos, size=lbl.size)
            lbl.bind(pos=lambda w,v: setattr(w.rect,'pos',v),
                     size=lambda w,v: setattr(w.rect,'size',v))

        head("DAILY HABITS", "#fff3cd", 230)
        head("GOAL", "#fff3cd", 55)
        week_colors = ["#f8cdd2","#c9f2d4","#cfe0f5","#fff0b3","#bff3ee"]
        for d in range(1,32):
            w = 0 if d<=7 else 1 if d<=14 else 2 if d<=21 else 3 if d<=28 else 4
            head(str(d), week_colors[w], 42)
        head("DONE", "#ffffff", 60)
        head("LEFT", "#ffffff", 60)

        self.done_labels = []
        self.left_labels = []
        for i,(name,goal) in enumerate(HABITS):
            grid.add_widget(Label(text=name, bold=True, font_size=12,
                color=(1,1,1,1), size_hint=(None,None), size=(230,44),
                halign="left", valign="middle", text_size=(220,44)))
            grid.add_widget(Label(text=str(goal), bold=True,
                size_hint=(None,None), size=(55,44)))
            for d in range(1,32):
                cb = CheckBox(active=bool(self.checks.get(f"{i}-{d}")),
                    size_hint=(None,None), size=(42,44),
                    color=get_color_from_hex("#00e676") if d==self.today else (1,1,1,1))
                cb.bind(active=lambda w,v,i=i,d=d: self.toggle(i,d,v))
                grid.add_widget(cb)
            dl = Label(text="0", bold=True, size_hint=(None,None), size=(60,44))
            ll = Label(text=str(goal), bold=True, color=get_color_from_hex("#ff1744"),
                       size_hint=(None,None), size=(60,44))
            self.done_labels.append(dl); self.left_labels.append(ll)
            grid.add_widget(dl); grid.add_widget(ll)

        scroll = ScrollView()
        scroll.add_widget(grid)
        self.add_widget(scroll)

        btn = Button(text="CLEAR MONTH", size_hint_y=None, height=50,
            background_color=get_color_from_hex("#ff0022"), bold=True)
        btn.bind(on_press=self.clear)
        self.add_widget(btn)
        self.refresh()

    def toggle(self,i,d,val):
        if val: self.checks[f"{i}-{d}"]=1
        else: self.checks.pop(f"{i}-{d}",None)
        json.dump(self.checks, open(SAVE_FILE,"w"))
        self.refresh()

    def refresh(self):
        today_done = 0
        for i,(name,goal) in enumerate(HABITS):
            done = sum(1 for d in range(1,32) if self.checks.get(f"{i}-{d}"))
            self.done_labels[i].text = str(done)
            self.left_labels[i].text = str(max(0,goal-done))
            if self.checks.get(f"{i}-{self.today}"): today_done += 1
        self.summary.text = f"Today Day {self.today}: {today_done}/{len(HABITS)} done"

    def clear(self,*a):
        self.checks={}
        json.dump(self.checks, open(SAVE_FILE,"w"))
        # restart screen
        self.clear_widgets(); self.__init__()

class SasukeApp(App):
    def build(self):
        self.title = "Sasuke"
        return Sasuke()

if __name__ == "__main__":
    SasukeApp().run()