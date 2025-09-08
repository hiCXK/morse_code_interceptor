# 🚀 Morse Code Interceptor

> A real-time computer vision application that detects and decodes Morse code signals sent via mobile flashlights, featuring a futuristic sci-fi inspired GUI.

---

## 📸 Demo
![Demo Screenshot](assets/demo.png)
*Example of the live video feed with Morse code detection and decoding.*

---

## ✨ Features
- **Real-time Morse Code Detection** using OpenCV
- Decodes flashlight signals into readable text with accurate dot/dash timing
- **Live Video Streaming** with visual indicators and bounding boxes
- **Futuristic Tkinter GUI** with custom sci-fi inspired design
- **Multi-threaded Processing** for smooth video capture and GUI responsiveness
- Portable — works with any standard webcam

---

## 🛠 Tech Stack
| Component      | Technology Used            |
|----------------|----------------------------|
| Programming Language | Python 3.x               |
| Computer Vision      | OpenCV                    |
| GUI Framework        | Tkinter + PIL             |
| Threading / Concurrency | Python `threading` & `queue` |
| Visualization & Styling | Custom Tkinter themes   |

---

## 📂 Project Structure
```
morse-code-interceptor/
│
├── morse_detector.py      # Core logic for detecting and decoding Morse code
├── gui.py                  # Tkinter-based GUI with live video feed
├── assets/                 # Images, demo screenshots, icons, etc.
├── requirements.txt        # Python dependencies
└── README.md               # Project documentation
```

---

## ⚡ How It Works
1. **Flashlight Detection:**  
   - OpenCV processes the video feed to identify bright spots.
   - Contour and brightness checks determine if a flashlight signal is present.

2. **Timing Analysis:**  
   - Measures how long the light stays ON or OFF to classify:
     - `.` (dot) for short bursts  
     - `-` (dash) for longer bursts  
     - Space detection for separating letters and words.

3. **Morse Code Decoding:**  
   - Uses a lookup dictionary to translate patterns into alphanumeric characters.

4. **User Interface:**  
   - The decoded message is displayed in real-time on a sci-fi themed GUI.

---

## 🚀 Getting Started

### 1️⃣ Prerequisites
Make sure you have Python 3.8+ installed.  
Install dependencies using:

```bash
pip install -r requirements.txt
```

### 2️⃣ Run the Application
```bash
python gui.py
```

---

## 📦 requirements.txt
```txt
opencv-python
pillow
```

---

## 🧪 Example Usage
- Point a mobile flashlight at the webcam.
- Blink short and long flashes to transmit Morse code.
- The application will detect and decode the message in real-time.

Example Morse Code:
```
... --- ...   →   SOS
```

---

## 🤝 Contributing
Contributions are welcome! Please open an issue or submit a pull request.
<!--
---

## 📜 License
This project is licensed under the MIT License.  
See the [LICENSE](LICENSE) file for details.
-->

---

## 🙌 Acknowledgments
- [OpenCV](https://opencv.org/) for powerful computer vision tools
- [Python Docs](https://docs.python.org/3/) for threading and Tkinter resources
- Inspiration from classic sci-fi interfaces for the GUI design
