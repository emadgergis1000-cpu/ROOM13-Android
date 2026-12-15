from kivy.app import App
from kivy.uix.widget import Widget
from kivy.clock import Clock
from kivy.graphics import Color, Rectangle, Ellipse
from kivy.core.text import Label as CoreLabel
from math import hypot

class Game(Widget):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.state="menu"; self.stage=1; self.level=1; self.held=set()
        self.reset(); self.state="menu"
        Clock.schedule_interval(self.update,1/60)
        self.bind(size=lambda *_: self.draw())

    def reset(self):
        self.hp=3 if self.level<3 else 2
        self.player=[145.,555.]; self.ghost=[330.,300.]
        self.key=[315.,625.]; self.door=[176.,684.]
        self.has_key=False; self.wait=150
        self.blocks=[(60,205,72,48),(270,205,78,48),(121,335,158,34),(60,412,66,62),(274,412,66,62)]
        self.state="play"; self.draw()

    def second(self):
        self.stage=2; self.player=[185.,665.]; self.ghost=[200.,315.]
        self.key=[72.,205.]; self.door=[176.,150.]; self.has_key=False
        self.wait=150
        self.blocks=[(75,260,250,34),(55,390,115,38),(230,500,115,38),(95,590,210,30)]
        self.state="play"; self.draw()

    def pos(self,x,y):
        return self.x+x*self.width/400,self.y+self.height-y*self.height/800

    def rect(self,x,y,w,h,c):
        a,b=self.pos(x,y+h); Color(*c)
        Rectangle(pos=(a,b),size=(w*self.width/400,h*self.height/800))

    def dot(self,x,y,r,c):
        a,b=self.pos(x-r,y+r); Color(*c)
        Ellipse(pos=(a,b),size=(2*r*self.width/400,2*r*self.height/800))

    def label(self,s,x,y,size,c=(.95,.9,.84)):
        l=CoreLabel(text=s,font_size=size,color=(*c,1)); l.refresh()
        a,b=self.pos(x,y); Color(1,1,1,1)
        Rectangle(texture=l.texture,pos=(a-l.texture.size[0]/2,b-l.texture.size[1]/2),size=l.texture.size)

    def draw(self):
        self.canvas.clear()
        with self.canvas:
            self.rect(0,0,400,800,(.025,.02,.03))
            if self.state=="menu":
                self.label("ROOM 13",200,210,54,(.85,.12,.22))
                self.label("THE HOTEL IS NOT EMPTY",200,275,18)
                for y,t,c in [(370,"EASY",(.18,.35,.22)),(460,"MEDIUM",(.48,.3,.13)),(550,"HARD",(.48,.1,.16))]:
                    self.rect(80,y,240,60,c); self.label(t,200,y+30,25)
                self.label("TAP A DIFFICULTY",200,660,17)
                return
            self.rect(20,25,360,745,(.1,.075,.085))
            self.label("ROOM 13",200,62,34,(.85,.12,.22))
            self.label("STAGE %d     HEALTH %d"%(self.stage,self.hp),200,108,17)
            self.rect(35,140,330,590,(.24,.19,.2))
            for x,y,w,h in self.blocks:self.rect(x,y,w,h,(.42,.24,.17))
            dx,dy=self.door; self.rect(dx,dy,48,28,(.78,.59,.25) if self.has_key else (.34,.21,.2))
            if not self.has_key:self.dot(*self.key,8,(.96,.73,.25))
            gx,gy=self.ghost; self.dot(gx,gy,15,(.58,.6,.68))
            px,py=self.player; self.dot(px+10,py+4,10,(.78,.56,.4)); self.rect(px,py+12,20,18,(.13,.4,.66))
            for x,y,t in [(105,744,"UP"),(45,770,"LEFT"),(105,770,"DOWN"),(165,770,"RIGHT"),(290,760,"USE")]:
                self.rect(x,y,55,28,(.38,.1,.15)); self.label(t,x+27,y+14,12)
            if self.state in ("won","lost","done"):
                self.rect(0,0,400,800,(.02,.01,.02))
                self.label("GAME OVER" if self.state=="lost" else ("TWO STAGES COMPLETE" if self.state=="done" else "STAGE 1 CLEAR"),200,350,30,(.88,.14,.22))
                self.label("TAP TO CONTINUE",200,420,18)

    def blocked(self,x,y):
        if x<35 or x+20>365 or y<140 or y+30>730:return True
        return any(x<a+w and x+20>a and y<b+h and y+30>b for a,b,w,h in self.blocks)

    def use(self):
        px,py=self.player
        if not self.has_key and hypot(px+10-self.key[0],py+15-self.key[1])<35:self.has_key=True
        elif hypot(px+10-self.door[0]-24,py+15-self.door[1]-14)<42 and self.has_key:self.state="won"
        self.draw()

    def on_touch_down(self,t):
        x=(t.x-self.x)*400/max(1,self.width); y=800-(t.y-self.y)*800/max(1,self.height)
        if self.state=="menu":
            self.level=1 if y<430 else (2 if y<520 else 3); self.stage=1; self.reset()
        elif self.state=="won":
            if self.stage==1:self.second()
            else:self.state="done"
        elif self.state in ("lost","done"):self.state="menu"
        elif self.state=="play":
            if x>275 and y>725:self.use()
            elif y>735:
                if x<100:self.held.add("left")
                elif x<160:self.held.add("up" if y<760 else "down")
                else:self.held.add("right")
        self.draw(); return True

    def on_touch_up(self,t):self.held.clear(); return True

    def update(self,dt):
        if self.state!="play":return
        dx=int("right" in self.held)-int("left" in self.held)
        dy=int("down" in self.held)-int("up" in self.held)
        nx=self.player[0]+dx*3; ny=self.player[1]+dy*3
        if not self.blocked(nx,self.player[1]):self.player[0]=nx
        if not self.blocked(self.player[0],ny):self.player[1]=ny
        if self.wait:self.wait-=1
        else:
            vx=self.player[0]+10-self.ghost[0]; vy=self.player[1]+15-self.ghost[1]; d=max(1,hypot(vx,vy))
            speed={1:.42,2:.55,3:.72}[self.level]
            self.ghost[0]+=vx/d*speed; self.ghost[1]+=vy/d*speed
            if hypot(vx,vy)<24:
                self.hp-=1; self.wait=100
                if self.hp<=0:self.state="lost"
        self.draw()

class Room13App(App):
    def build(self):return Game()

if __name__=="__main__":Room13App().run()
