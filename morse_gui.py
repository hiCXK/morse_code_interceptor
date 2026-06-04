import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import cv2
from morse_detector import MorseDetector
import threading
import queue

class MorseGUI:
    def __init__(self, window):
        self.window = window
        self.window.title("Morse Code Detector")
        self.window.geometry("680x610")

        # Create main container
        self.main_container = ttk.Frame(window, padding="10")
        self.main_container.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.main_container.columnconfigure(0, weight=1)
        self.main_container.rowconfigure(1, weight=1)

        # Create video frame
        self.video_label = ttk.Label(self.main_container)
        self.video_label.grid(row=0, column=0, padx=5, pady=5, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Create text display frame
        self.text_frame = ttk.Frame(self.main_container)
        self.text_frame.grid(row=1, column=0, padx=5, pady=5, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Create text widget for displaying decoded messages
        self.text_display = tk.Text(self.text_frame, height=10, width=50, wrap=tk.WORD)
        self.text_display.pack(fill=tk.BOTH, expand=True)

        # Create status bar
        self.status_var = tk.StringVar()
        self.status_bar = ttk.Label(self.main_container, textvariable=self.status_var)
        self.status_bar.grid(row=2, column=0, padx=5, pady=5, sticky=(tk.W, tk.E))

        # Initialize video capture and detector
        self.cap = cv2.VideoCapture(0)
        self.detector = MorseDetector()
        
        # Create a queue for thread-safe communication
        self.message_queue = queue.Queue()

        # Start video processing thread
        self.running = True
        self.thread = threading.Thread(target=self.process_video)
        self.thread.daemon = True
        self.thread.start()

        # Schedule the first update
        self.window.after(10, self.update_gui)

        # Bind cleanup to window closing
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)

    def process_video(self):
        while self.running:
            ret, frame = self.cap.read()
            if ret:
                # Process frame and get any new decoded text
                processed_frame, new_text = self.detector.process_frame(frame)
                
                # Convert frame for display
                rgb_frame = cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(rgb_frame)
                img = img.resize((640, 480))
                img_tk = ImageTk.PhotoImage(image=img)
                
                # Put both the image and any new text in the queue
                self.message_queue.put(('image', img_tk))
                if new_text:
                    self.message_queue.put(('text', new_text))

    def update_gui(self):
        try:
            while True:  # Process all pending messages
                msg_type, data = self.message_queue.get_nowait()
                if msg_type == 'image':
                    self.video_label.configure(image=data)
                    self.video_label.image = data  # Keep a reference
                elif msg_type == 'text':
                    self.text_display.insert(tk.END, data + " ")
                    self.text_display.see(tk.END)  # Auto-scroll to bottom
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