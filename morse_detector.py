import cv2
import numpy as np
import time

class MorseDetector:
    def __init__(self):
        self.MORSE_CODE_DICT = {
            '.-': 'A', '-...': 'B', '-.-.': 'C', '-..': 'D', '.': 'E', '..-.': 'F',
            '--.': 'G', '....': 'H', '..': 'I', '.---': 'J', '-.-': 'K', '.-..': 'L',
            '--': 'M', '-.': 'N', '---': 'O', '.--.': 'P', '--.-': 'Q', '.-.': 'R',
            '...': 'S', '-': 'T', '..-': 'U', '...-': 'V', '.--': 'W', '-..-': 'X',
            '-.--': 'Y', '--..': 'Z', '-----': '0', '.----': '1', '..---': '2',
            '...--': '3', '....-': '4', '.....': '5', '-....': '6', '--...': '7',
            '---..': '8', '----.': '9',
        }
        self.morse_sequence = ''
        self.flash_on = False
        self.flash_start_time = None
        self.dot_duration = 0.206
        self.space_duration = 0.618
        self.current_message = ''

    def detect_mobile_flashlight(self, frame, brightness_threshold=240, area_threshold=300, aspect_ratio_threshold=(0.8, 1.2)):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        _, bright_spots = cv2.threshold(blurred, brightness_threshold, 255, cv2.THRESH_BINARY)
        contours, _ = cv2.findContours(bright_spots, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            area = cv2.contourArea(contour)
            
            if area > area_threshold:
                (x, y, w, h) = cv2.boundingRect(contour)
                aspect_ratio = float(w) / h
                
                if aspect_ratio_threshold[0] <= aspect_ratio <= aspect_ratio_threshold[1]:
                    if cv2.mean(gray[y:y+h, x:x+w])[0] > brightness_threshold:
                        return True, (x, y, w, h)

        return False, None

    def decode_morse(self, morse_sequence):
        words = morse_sequence.split('   ')
        decoded_message = ''
        
        for word in words:
            letters = word.split(' ')
            for letter in letters:
                decoded_message += self.MORSE_CODE_DICT.get(letter, '')
            decoded_message += ' '
        
        return decoded_message.strip()

    def process_frame(self, frame):
        flashlight_detected, bbox = self.detect_mobile_flashlight(frame)
        current_time = time.time()
        new_text = None

        if flashlight_detected:
            if not self.flash_on:
                self.flash_on = True
                self.flash_start_time = current_time
            if bbox:
                x, y, w, h = bbox
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        else:
            if self.flash_on:
                self.flash_on = False
                flash_duration = current_time - self.flash_start_time
                
                if flash_duration < self.dot_duration:
                    self.morse_sequence += '.'
                else:
                    self.morse_sequence += '-'

        if not self.flash_on and self.flash_start_time is not None:
            if current_time - self.flash_start_time > self.space_duration:
                self.morse_sequence += ' '
                self.flash_start_time = None
                
                if self.morse_sequence:
                    new_text = self.decode_morse(self.morse_sequence)
                    self.morse_sequence = ''

        # Add status text to frame
        status_text = "Flashlight Detected" if flashlight_detected else "Flashlight Not Detected"
        color = (0, 255, 0) if flashlight_detected else (0, 0, 255)
        cv2.putText(frame, status_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2, cv2.LINE_AA)

        return frame, new_text