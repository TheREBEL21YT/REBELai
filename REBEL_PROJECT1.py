import google.generativeai as genai
import os
import tkinter as tk
from tkinter import scrolledtext, ttk
from dotenv import load_dotenv
import threading
from datetime import datetime
import pyttsx3
import pygame  # For better sound handling

# Load API key from .env file (recommended for security)
load_dotenv()
api_key = os.getenv('GEMINI_API_KEY')

# If you don't have a .env file, use your API key directly
api_key = "AIzaSyCbq9s2RyO8fqS5mv6yOljXJLBpmwFLaG8"

# Configure the Gemini API
genai.configure(api_key=api_key)

class GeminiChatApp:
    def __init__(self, root):
        self.root = root
        self.root.title("REBEL's AI Assistant")
        self.root.geometry("800x600")
        self.root.minsize(650, 500)
        self.root.configure(bg="#191970")  # Deep midnight blue
        
        # Initialize sound system
        pygame.mixer.init()
        
        # User's name
        self.user_name = ""
        
        # Initialize text-to-speech engine
        self.init_tts_engine()
        
        # Create the chat model
        self.setup_model()
        
        # Create the UI elements
        self.create_widgets()
        
        # Ask for user's name with voice interaction
        self.root.after(500, self.ask_name_with_voice)
        
    def ask_name_with_voice(self):
        """Ask for the user's name using voice interaction"""
        # First, speak to the user
        greeting = "Hi there! I'm REBEL's AI Assistant. What's your name?"
        self.speak_text(greeting)
        
        # Show a dialog box
        name_dialog = tk.Toplevel(self.root)
        name_dialog.title("Welcome")
        name_dialog.geometry("400x200")
        name_dialog.configure(bg="#262673")
        name_dialog.transient(self.root)
        name_dialog.grab_set()
        
        # Center the dialog
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (400 // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (200 // 2)
        name_dialog.geometry(f"+{x}+{y}")
        
        # Add content to the dialog
        tk.Label(
            name_dialog,
            text=greeting,
            font=("Montserrat", 14),
            bg="#262673",
            fg="#FFFFFF",
            wraplength=350
        ).pack(pady=(20, 15))
        
        name_var = tk.StringVar()
        name_entry = tk.Entry(
            name_dialog,
            textvariable=name_var,
            font=("Segoe UI", 14),
            bg="#483D8B",
            fg="#FFFFFF",
            insertbackground="#FFFFFF",
            borderwidth=0,
            width=25
        )
        name_entry.pack(pady=10, ipady=8)
        name_entry.focus_set()
        
        def submit_name():
            self.user_name = name_var.get().strip()
            if not self.user_name:
                self.user_name = "friend"
            name_dialog.destroy()
            self.welcome_user()
            
        submit_button = tk.Button(
            name_dialog,
            text="Let's Chat!",
            font=("Montserrat", 12, "bold"),
            bg="#9370DB",  # Medium purple
            fg="#FFFFFF",
            padx=15,
            pady=5,
            borderwidth=0,
            activebackground="#8A2BE2",  # Blue violet
            command=submit_name
        )
        submit_button.pack(pady=15)
        
        # Bind Enter key to submit
        name_entry.bind("<Return>", lambda event: submit_name())
        
    def welcome_user(self):
        """Welcome the user by name"""
        welcome_msg = f"Hey there, genius {self.user_name}! \nI'm here to make your day easier!"
        
        # Add welcome message to chat
        self.chat_display.configure(state="normal")
        self.chat_display.insert(tk.END, welcome_msg + "\n\n", "assistant")
        self.chat_display.configure(state="disabled")
        
        # Speak the welcome message
        self.speak_text(welcome_msg)
        
    def init_tts_engine(self):
        """Initialize the text-to-speech engine with Speechify-like voice settings"""
        self.tts_engine = pyttsx3.init()
        
        # Get available voices
        voices = self.tts_engine.getProperty('voices')
        
        # Try to find a high-quality voice that sounds like Speechify
        # Speechify often uses premium voices, but we'll try to find the best available
        target_voice = None
        
        # Common high-quality voices to look for
        quality_voices = ["david", "mark", "samantha", "susan", "karen", "alex"]
        
        # First try to find one of the preferred voices
        for voice in voices:
            if any(name in voice.id.lower() for name in quality_voices):
                target_voice = voice.id
                break
        
        # If no preferred voice found, use the first available voice
        if not target_voice and voices:
            target_voice = voices[0].id
            
        if target_voice:
            self.tts_engine.setProperty('voice', target_voice)
        
        # Speechify-like settings - clear, well-paced, and easy to understand
        self.tts_engine.setProperty('rate', 170)  # Slightly faster than default
        self.tts_engine.setProperty('volume', 0.9)  # Higher volume
        
        # Try to set a more natural pitch
        try:
            self.tts_engine.setProperty('pitch', 110)  # Slightly higher pitch
        except:
            pass
    
    def speak_text(self, text):
        """Speak the given text using TTS with Speechify-like qualities"""
        # Clean the text
        cleaned_text = ''.join(c for c in text if c.isprintable())
        
        # Play a subtle sound before speaking (Speechify-like feature)
        self.play_subtle_sound()
        
        # Run speech in a separate thread
        threading.Thread(target=self._speak_thread, args=(cleaned_text,), daemon=True).start()
    
    def play_subtle_sound(self):
        """Play a subtle notification sound before speaking"""
        # This is a placeholder - in a real implementation, you'd have a sound file
        pass
    
    def _speak_thread(self, text):
        """Thread function to speak text"""
        # Speechify uses clear pauses between sentences
        # We'll simulate this by adding slight pauses
        sentences = text.split('.')
        for sentence in sentences:
            if sentence.strip():
                self.tts_engine.say(sentence.strip())
                self.tts_engine.runAndWait()
                # Brief pause between sentences
                pygame.time.wait(300)
        
    def setup_model(self):
        """Set up the Gemini model instance"""
        generation_config = {
            "temperature": 0.8,
            "top_p": 0.95,
            "top_k": 40,
            "max_output_tokens": 256,  # Shorter responses
        }
        
        self.model = genai.GenerativeModel(
            model_name='gemini-2.0-flash',
            generation_config=generation_config
        )
        
        self.chat = self.model.start_chat(history=[])
    
    def create_widgets(self):
        """Create the GUI elements with beautiful interface"""
        # Main frame
        main_frame = tk.Frame(self.root, bg="#191970")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Gradient header frame
        header_frame = tk.Frame(main_frame, bg="#9370DB", height=70)  # Purple
        header_frame.pack(fill=tk.X, pady=(0, 10))
        header_frame.pack_propagate(False)
        
        # App title
        title_label = tk.Label(
            header_frame, 
            text="REBEL's AI Friend", 
            font=("Montserrat", 22, "bold"),
            fg="#FFFFFF",
            bg="#9370DB",
            padx=20
        )
        title_label.pack(side=tk.LEFT, pady=15)
        
        # Voice toggle with better label
        self.tts_enabled = tk.BooleanVar(value=True)
        voice_frame = tk.Frame(header_frame, bg="#9370DB")
        voice_frame.pack(side=tk.RIGHT, padx=20)
        
        voice_label = tk.Label(
            voice_frame,
            text="Voice:",
            font=("Montserrat", 12),
            bg="#9370DB",
            fg="#FFFFFF"
        )
        voice_label.pack(side=tk.LEFT, padx=(0, 5))
        
        style = ttk.Style()
        style.configure("Switch.TCheckbutton", 
                        background="#9370DB", 
                        foreground="#FFFFFF")
        
        self.tts_button = ttk.Checkbutton(
            voice_frame,
            variable=self.tts_enabled,
            style="Switch.TCheckbutton"
        )
        self.tts_button.pack(side=tk.LEFT)
        
        # Chat display with rounded corners effect
        chat_frame = tk.Frame(main_frame, bg="#191970", padx=2, pady=2)
        chat_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 15))
        
        self.chat_display = scrolledtext.ScrolledText(
            chat_frame,
            wrap=tk.WORD,
            font=("Segoe UI", 12),
            bg="#262673",  # Slightly lighter than background
            fg="#E6E6FA",  # Lavender
            padx=20,
            pady=20,
            borderwidth=0,
            insertbackground="#FFFFFF"
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True)
        self.chat_display.configure(state="disabled")
        
        # Message styling
        self.chat_display.tag_configure("user", foreground="#FFD700", font=("Segoe UI", 12, "bold"))  # Gold
        self.chat_display.tag_configure("assistant", foreground="#F0E68C", font=("Segoe UI", 12))  # Khaki
        self.chat_display.tag_configure("system", foreground="#D8BFD8", font=("Segoe UI", 11, "italic"))  # Thistle
        self.chat_display.tag_configure("error", foreground="#FF6347", font=("Segoe UI", 12, "bold"))  # Tomato
        
        # Bottom frame for input
        bottom_frame = tk.Frame(main_frame, bg="#191970")
        bottom_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        # Input field with rounded appearance
        input_frame = tk.Frame(bottom_frame, bg="#4B0082", padx=3, pady=3, bd=0)  # Indigo
        input_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.user_input = tk.Text(
            input_frame,
            height=2,
            width=1,  # Will expand with pack
            font=("Segoe UI", 12),
            bg="#483D8B",  # Dark slate blue
            fg="#E6E6FA",  # Lavender
            padx=15,
            pady=12,
            borderwidth=0,
            insertbackground="#FFFFFF",  # White cursor
            wrap=tk.WORD
        )
        self.user_input.pack(fill=tk.X, side=tk.LEFT, expand=True)
        self.user_input.bind("<Return>", self.send_message_event)
        self.user_input.focus_set()
        
        # Placeholder text
        self.user_input.insert("1.0", "Type your message here...")
        self.user_input.bind("<FocusIn>", self.clear_placeholder)
        self.user_input.bind("<FocusOut>", self.add_placeholder)
        self.user_input.tag_configure("placeholder", foreground="#B0C4DE")  # Light steel blue
        self.user_input.tag_add("placeholder", "1.0", "end")
        
        # Send button
        send_button = tk.Button(
            input_frame,
            text="Send",
            font=("Montserrat", 11, "bold"),
            bg="#9370DB",  # Medium purple
            fg="#FFFFFF",
            padx=15,
            pady=5,
            borderwidth=0,
            activebackground="#8A2BE2",  # Blue violet
            activeforeground="#FFFFFF",
            cursor="hand2",
            command=self.send_message
        )
        send_button.pack(side=tk.RIGHT, padx=5)
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        status_bar = tk.Label(
            bottom_frame,
            textvariable=self.status_var,
            font=("Segoe UI", 10),
            bg="#191970",
            fg="#B0C4DE",  # Light steel blue
            bd=0,
            anchor=tk.W,
            padx=5
        )
        status_bar.pack(fill=tk.X)
        
    def clear_placeholder(self, event):
        """Clear placeholder text when input field is focused"""
        if self.user_input.get("1.0", "end-1c") == "Type your message here...":
            self.user_input.delete("1.0", tk.END)
            self.user_input.tag_remove("placeholder", "1.0", "end")
    
    def add_placeholder(self, event):
        """Add placeholder text when input field loses focus"""
        if not self.user_input.get("1.0", "end-1c").strip():
            self.user_input.insert("1.0", "Type your message here...")
            self.user_input.tag_add("placeholder", "1.0", "end")
    
    def send_message_event(self, event):
        """Handle the Enter key press event"""
        if not (event.state & 0x0001):  # Check if shift is not pressed
            self.send_message()
            return "break"  # Prevents the default behavior (newline)
        return None
    
    def send_message(self):
        """Send user message to Gemini and display response"""
        # Get user input
        user_message = self.user_input.get("1.0", tk.END).strip()
        
        # Ignore if it's just the placeholder or empty
        if not user_message or user_message == "Type your message here...":
            return
        
        # Clear input field
        self.user_input.delete("1.0", tk.END)
        
        # Enable chat display for updating
        self.chat_display.configure(state="normal")
        
        # Display user message
        timestamp = datetime.now().strftime("%H:%M")
        self.chat_display.insert(tk.END, f"You ({timestamp}):\n", "user")
        self.chat_display.insert(tk.END, f"{user_message}\n\n")
        
        # Exit command
        if user_message.lower() in ["exit", "quit", "bye"]:
            goodbye_msg = f"Bye {self.user_name}! Talk to you later!"
            self.chat_display.insert(tk.END, goodbye_msg + "\n\n", "assistant")
            
            # Speak goodbye if TTS is enabled
            if self.tts_enabled.get():
                self.speak_text(goodbye_msg)
            
            self.chat_display.configure(state="disabled")
            self.chat_display.see(tk.END)
            self.root.after(2000, self.root.destroy)
            return
        
        # Update status
        self.status_var.set("Thinking...")
        
        # Process in a separate thread
        threading.Thread(target=self.process_response, args=(user_message,), daemon=True).start()
        
        # Scroll to the bottom
        self.chat_display.see(tk.END)
        self.chat_display.configure(state="disabled")
    
    def process_response(self, user_message):
        """Process the response in a separate thread"""
        try:
            # Add instruction for short, casual responses that use the user's name
            prompt = f"""
            Respond to this message from {self.user_name} with a short, casual response.
            Keep your response friendly, brief (1-3 sentences), and conversational.
            Use {self.user_name}'s name in your response.
            Avoid formal language and use casual phrases.
            
            Here's the message: {user_message}
            """
            
            # Get response from Gemini
            response = self.chat.send_message(prompt)
            
            # Update UI in main thread
            self.root.after(0, self.update_with_response, response.text)
            
        except Exception as e:
            error_message = f"Error: {str(e)}"
            self.root.after(0, self.update_with_error, error_message)
    
    def update_with_response(self, response_text):
        """Update UI with assistant response"""
        self.chat_display.configure(state="normal")
        timestamp = datetime.now().strftime("%H:%M")
        self.chat_display.insert(tk.END, f"REBEL ({timestamp}):\n", "assistant")
        self.chat_display.insert(tk.END, f"{response_text}\n\n")
        self.chat_display.configure(state="disabled")
        self.chat_display.see(tk.END)
        
        # Speak response if TTS is enabled
        if self.tts_enabled.get():
            self.speak_text(response_text)
        
        # Reset status
        self.status_var.set("Ready")
    
    def update_with_error(self, error_message):
        """Update UI with error message"""
        self.chat_display.configure(state="normal")
        self.chat_display.insert(tk.END, f"{error_message}\n\n", "error")
        self.chat_display.configure(state="disabled")
        self.chat_display.see(tk.END)
        
        # Reset status
        self.status_var.set("Error occurred")

if __name__ == "__main__":
    # Create the main window
    root = tk.Tk()
    app = GeminiChatApp(root)
    
    # Start the application
    root.mainloop()