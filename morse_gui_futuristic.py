import tkinter as tk
from tkinter import ttk
import tkinter.font as tkFont
from PIL import Image, ImageTk
import cv2
from morse_detector import MorseDetector
import threading
import queue
import time
from math import cos, sin, pi

class SciFiStyle:
    BG_COLOR = "#0A0A1F"  # dark blue-black
    TEXT_COLOR = "#00FF99"  # neon green
    ACCENT_COLOR = "#0066FF"  # bright blue
    SECONDARY_COLOR = "#1A1A3F"  # lighter blue
    HIGHLIGHT_COLOR = "#FF0066"  # neon pink
    
    @staticmethod
    def setup_styles():
        style = ttk.Style()
        style.configure("Sci.TFrame", background=SciFiStyle.BG_COLOR)
        style.configure("Sci.TLabel", 
                       background=SciFiStyle.BG_COLOR, 
                       foreground=SciFiStyle.TEXT_COLOR)
        style.configure("Status.TLabel", 
                       background=SciFiStyle.SECONDARY_COLOR, 
                       foreground=SciFiStyle.TEXT_COLOR,
                       padding=5)
        style.configure("Title.TLabel", 
                       background=SciFiStyle.BG_COLOR, 
                       foreground=SciFiStyle.HIGHLIGHT_COLOR,
                       font=('Courier', 16, 'bold'))

class MorseGUI:
    def __init__(self, window):
        # Initialize core attributes first
        self.window = window
        self.window.title("MORSE CODE INTERCEPTOR")
        self.window.geometry("710x850")                                            #this is window's size
        self.window.configure(bg=SciFiStyle.BG_COLOR)
        
        # Initialize control variables
        self.running = True  # Moved this up
        self.scanning_dots = 0
        self.message_queue = queue.Queue()
        
        # Setup sci-fi styles
        SciFiStyle.setup_styles()
        
        # Create main container
        self.main_container = ttk.Frame(window, style="Sci.TFrame", padding="20")
        self.main_container.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.window.columnconfigure(0, weight=1)
        self.window.rowconfigure(0, weight=1)

        # Title
        title_label = ttk.Label(self.main_container, 
                              text="MORSE SIGNAL INTERCEPTOR",
                              style="Title.TLabel")
        title_label.grid(row=0, column=0, pady=(0, 20))

        # Video frame
        self.video_frame = ttk.Frame(self.main_container, style="Sci.TFrame")
        self.video_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.video_label = ttk.Label(self.video_frame, style="Sci.TLabel")
        self.video_label.pack(padx=2, pady=2)

        # Scanning status display
        self.status_frame = ttk.Frame(self.main_container, style="Sci.TFrame")
        self.status_frame.grid(row=2, column=0, pady=10)
        
        self.scanning_label = ttk.Label(self.status_frame, 
                                      text="⚡ SCANNING FOR SIGNALS ⚡",
                                      style="Status.TLabel")
        self.scanning_label.pack()

        # Text display frame
        self.text_frame = ttk.Frame(self.main_container, style="Sci.TFrame")
        self.text_frame.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Custom font
        custom_font = tkFont.Font(family="Courier", size=12)
        
        # Text widget
        self.text_display = tk.Text(self.text_frame, 
                                  height=10, 
                                  width=60,
                                  bg=SciFiStyle.SECONDARY_COLOR,
                                  fg=SciFiStyle.TEXT_COLOR,
                                  insertbackground=SciFiStyle.HIGHLIGHT_COLOR,
                                  font=custom_font,
                                  wrap=tk.WORD,
                                  padx=10,
                                  pady=10)
        self.text_display.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)

        # Text display border effect
        self.text_display.configure(
            relief=tk.RIDGE,
            borderwidth=3,
            highlightthickness=1,
            highlightcolor=SciFiStyle.ACCENT_COLOR,
            highlightbackground=SciFiStyle.HIGHLIGHT_COLOR
        )

        # Status bar
        self.status_var = tk.StringVar(value="SYSTEM READY • AWAITING SIGNALS")
        self.status_bar = ttk.Label(self.main_container, 
                                  textvariable=self.status_var,
                                  style="Status.TLabel")
        self.status_bar.grid(row=4, column=0, pady=(10, 0), sticky=(tk.W, tk.E))

        # Initialize video capture and detector
        self.cap = cv2.VideoCapture(0)
        self.detector = MorseDetector()

        # Start animations and processing
        self.update_scanning_animation()
        
        # Start video processing thread
        self.thread = threading.Thread(target=self.process_video)
        self.thread.daemon = True
        self.thread.start()

        # Schedule the first GUI update
        self.window.after(10, self.update_gui)

        # Bind cleanup to window closing
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)

    def update_scanning_animation(self):
        if self.running:
            self.scanning_dots = (self.scanning_dots + 1) % 4
            dots = "." * self.scanning_dots + " " * (3 - self.scanning_dots)
            self.scanning_label.configure(text=f"⚡ SCANNING FOR SIGNALS{dots} ⚡")
            self.window.after(500, self.update_scanning_animation)

    def process_video(self):
        while self.running:
            ret, frame = self.cap.read()
            if ret:
                # Add tech overlay
                overlay = frame.copy()
                cv2.line(overlay, (0, frame.shape[0]//2), 
                        (frame.shape[1], frame.shape[0]//2), 
                        (0, 255, 0), 1)
                cv2.line(overlay, (frame.shape[1]//2, 0), 
                        (frame.shape[1]//2, frame.shape[0]), 
                        (0, 255, 0), 1)
                frame = cv2.addWeighted(overlay, 0.1, frame, 0.9, 0)

                processed_frame, new_text = self.detector.process_frame(frame)
                self.add_frame_effects(processed_frame)
                
                rgb_frame = cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(rgb_frame)
                img = img.resize((640, 480))                                        #this is video's size
                img_tk = ImageTk.PhotoImage(image=img)
                
                self.message_queue.put(('image', img_tk))
                # self.message_queue.put(('text', f"[DECODED]"))
                if new_text:
                    self.message_queue.put(('text', f"{new_text}"))

    def add_frame_effects(self, frame):
        # Frame counter
        cv2.putText(frame, f"FRAME: {int(time.time()*10)}", 
                   (10, frame.shape[0]-20), 
                   cv2.FONT_HERSHEY_COMPLEX_SMALL, 
                   0.7, 
                   (0, 255, 0), 
                   1)
        
        # Corner brackets
        size = 20
        color = (0, 255, 0)
        thickness = 2
        
        # Top-left
        cv2.line(frame, (0, 0), (size, 0), color, thickness)
        cv2.line(frame, (0, 0), (0, size), color, thickness)
        
        # Top-right
        cv2.line(frame, (frame.shape[1]-size, 0), (frame.shape[1], 0), color, thickness)
        cv2.line(frame, (frame.shape[1], 0), (frame.shape[1], size), color, thickness)
        
        # Bottom-left
        cv2.line(frame, (0, frame.shape[0]), (size, frame.shape[0]), color, thickness)
        cv2.line(frame, (0, frame.shape[0]-size), (0, frame.shape[0]), color, thickness)
        
        # Bottom-right
        cv2.line(frame, (frame.shape[1]-size, frame.shape[0]), (frame.shape[1], frame.shape[0]), color, thickness)
        cv2.line(frame, (frame.shape[1], frame.shape[0]-size), (frame.shape[1], frame.shape[0]), color, thickness)

    def update_gui(self):
        try:
            while True:
                msg_type, data = self.message_queue.get_nowait()
                if msg_type == 'image':
                    self.video_label.configure(image=data)
                    self.video_label.image = data
                elif msg_type == 'text':
                    self.text_display.insert(tk.END, data)
                    self.text_display.see(tk.END)
                    self.status_var.set("INCOMING TRANSMISSION DECODED")
                    self.window.after(1000, lambda: self.status_var.set("SYSTEM READY • AWAITING SIGNALS"))
        except queue.Empty:
            pass
        
        if self.running:
            self.window.after(10, self.update_gui)

    def on_closing(self):
        self.running = False
        if self.cap.isOpened():
            self.cap.release()
        self.window.destroy()

def main():
    root = tk.Tk()
    app = MorseGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()