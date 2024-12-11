import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.widgets import Button

# 波のパラメータ
amplitude = 1
wavelength = 2 * np.pi
speed = 1

# グラフの設定
fig, ax = plt.subplots()
plt.ylim(-1.5, 1.5)
plt.subplots_adjust(bottom=0.2)
x = np.linspace(0, 10, 1000)
line, = ax.plot(x, np.zeros_like(x))

# x軸を点線で表示
ax.axhline(0, color='black', linestyle='--')
ax.axvline(0, color='black')

# 赤い点の初期設定
point, = ax.plot([0], [0], 'ro')

# アニメーションの初期化関数
def init():
    line.set_ydata(np.zeros_like(x))
    return line,

# アニメーションの更新関数
def update(t):
    y = np.where(x <= speed * t, -amplitude * np.sin(2 * np.pi * (x - speed * t) / wavelength), 0)
    line.set_ydata(y)
    
    # 赤い点の位置を更新
    point_y = amplitude * np.sin(2 * np.pi * speed * t / wavelength)
    point.set_data([0], [point_y])
    return line, point

# スタートボタンのコールバック関数
def start(event):
    ani.event_source.start()

# ストップボタンのコールバック関数
def stop(event):
    ani.event_source.stop()

# リセットボタンのコールバック関数
def reset(event):
    ani.event_source.stop()
    line.set_ydata(np.zeros_like(x))
    ani.frame_seq = ani.new_frame_seq()  # Reset the frame sequence to start from t=0
    plt.draw()

# ボタンの設定
ax_start = plt.axes([0.1, 0.05, 0.1, 0.075])
ax_stop = plt.axes([0.21, 0.05, 0.1, 0.075])
ax_reset = plt.axes([0.32, 0.05, 0.1, 0.075])
btn_start = Button(ax_start, 'Start')
btn_stop = Button(ax_stop, 'Stop')
btn_reset = Button(ax_reset, 'Reset')
btn_start.on_clicked(start)
btn_stop.on_clicked(stop)
btn_reset.on_clicked(reset)

# アニメーションの設定
ani = animation.FuncAnimation(fig, update, frames=np.arange(0, 10, 0.05), init_func=init, blit=True, interval=20)

plt.show()