import tkinter as tk
from tkinter import filedialog, scrolledtext, messagebox
from tkinter import ttk
import threading
import sys
import os
import re
from Agent import MedicalCodingAgent
from mistral_implementation import MistralImplementation
from PIL import Image, ImageTk
import time
import subprocess
import platform
from dotenv import load_dotenv

load_dotenv()

class MediSuiteGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("MediSuite - AI Medical Coding")
        self.root.geometry("1000x700")  # Slightly smaller initial window
        self.root.configure(bg="#0f172a")  # Dark navy background
        
        # Set app icon if available
        try:
            icon_path = "medisuite_icon.ico"
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
        except:
            pass
        
        # Initialize LLM (Fixed: was missing, causing TypeError)
        api_key = os.getenv('MISTRAL_API_KEY', '')
        if not api_key:
            # Show warning but allow app to start
            messagebox.showwarning(
                "API Key Missing",
                "MISTRAL_API_KEY environment variable not set.\n\n"
                "The app will start but LLM features won't work.\n\n"
                "Please set the environment variable:\n"
                "Windows: set MISTRAL_API_KEY=your-key-here\n"
                "Linux/Mac: export MISTRAL_API_KEY=your-key-here"
            )
            api_key = "dummy-key-for-testing"
        
        llm = MistralImplementation(api_key=api_key)
        self.agent = MedicalCodingAgent(
            llm=llm,
            tesseract_cmd=r'C:\Program Files\Tesseract-OCR\tesseract.exe',
            poppler_path=r'C:\poppler\poppler-24.08.0\Library\bin'
        )
        self.agent_output_lock = threading.Lock()
        self.conversation_thread = None
        self.user_input_ready = threading.Event()
        self.user_input_value = ""
        self.agent.current_state = "greeting"
        self.upload_enabled = False  # Track if upload is enabled
        self.pdf_preview_window = None  # For PDF preview window
        
        # Load images for buttons
        self.load_images()
        
        # Create UI elements
        self.create_widgets()
        
        # Start with greeting
        self.start_greeting()
        
        # Apply animations
        self.animate_startup()


    def load_images(self):
        # Create placeholder images if actual images aren't available
        self.send_icon = self.create_circle_image("#10b981", 20, "➤")
        self.upload_icon = self.create_circle_image("#2563eb", 20, "↑")
        self.reset_icon = self.create_circle_image("#f97316", 20, "↺")
        
    def create_circle_image(self, color, size, text):
        # Create a circular image with text
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        from PIL import ImageDraw, ImageFont
        draw = ImageDraw.Draw(img)
        draw.ellipse((0, 0, size-1, size-1), fill=color)
        
        # Add text
        try:
            font = ImageFont.truetype("arial.ttf", size//2)
        except:
            font = ImageFont.load_default()
            
        # Fix for newer Pillow versions where textsize is deprecated
        try:
            # For newer Pillow versions
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
        except AttributeError:
            try:
                # For older Pillow versions
                text_width, text_height = draw.textsize(text, font=font)
            except:
                # Fallback if both methods fail
                text_width = size // 2
                text_height = size // 2
                
        position = ((size-text_width)//2, (size-text_height)//2)
        draw.text(position, text, fill="white", font=font)
        
        return ImageTk.PhotoImage(img)

    def create_widgets(self):
        # Configure custom styles
        self.configure_styles()
        
        # Main container with dark theme
        self.main_container = tk.Frame(self.root, bg="#0f172a")
        self.main_container.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        
        # Header with logo and title
        self.create_header()
        
        # Chat history with modern styling
        self.create_chat_area()
        
        # Input area with shadow effect
        self.create_input_area()
        
        # Status bar
        self.create_status_bar()

    def configure_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        # Premium Dark Theme Color Palette
        primary_color = '#06b6d4'      # Cyan (modern, tech)
        primary_hover = '#0891b2'      # Darker cyan
        accent_color = '#a855f7'       # Purple (premium accent)
        accent_hover = '#9333ea'       # Darker purple
        success_color = '#10b981'      # Emerald green
        danger_color = '#ef4444'       # Red
        bg_dark = '#0f172a'            # Deep navy (main bg)
        bg_card = '#1e293b'            # Slate 800 (cards)
        bg_input = '#334155'           # Slate 700 (inputs)
        text_primary = '#f1f5f9'       # Light slate (main text)
        text_secondary = '#94a3b8'     # Slate 400 (secondary text)
        text_accent = '#06b6d4'        # Cyan (accented text)
        border_color = '#475569'       # Slate 600 (borders)
        border_glow = '#0ea5e9'        # Sky blue (glow effect)
        
        # Configure button styles
        style.configure('Rounded.TButton',
            font=('Segoe UI', 11, 'bold'),
            background=primary_color,
            foreground='white',
            borderwidth=0,
            focusthickness=3,
            focuscolor=accent_color,
            padding=(15, 10))
        
        style.map('Rounded.TButton',
            background=[('active', primary_hover)],
            foreground=[('active', 'white')])
            
        # Secondary button style
        style.configure('Secondary.TButton',
            font=('Segoe UI', 11, 'bold'),
            background='#6366f1',
            foreground='white',
            borderwidth=0,
            focusthickness=3,
            focuscolor='#4f46e5',
            padding=(15, 10))
            
        style.map('Secondary.TButton',
            background=[('active', '#4f46e5')],
            foreground=[('active', 'white')])
        
        # Label style
        style.configure('TLabel',
            font=('Segoe UI', 11),
            background=bg_dark)
        
        # Frame style
        style.configure('TFrame',
            background=bg_dark)


    def create_header(self):
        # Dark header with gradient effect
        header_frame = tk.Frame(self.main_container, bg="#1e293b", bd=0, highlightthickness=0)
        header_frame.pack(fill=tk.X, pady=(0, 25))
        
        # Inner frame for padding
        inner_header = tk.Frame(header_frame, bg="#1e293b")
        inner_header.pack(fill=tk.X, padx=25, pady=20)
        
        # Left side - Logo and title
        left_frame = tk.Frame(inner_header, bg="#1e293b")
        left_frame.pack(side=tk.LEFT)
        
        # App logo with neon glow effect
        logo_text = "⚕️"
        logo_label = tk.Label(left_frame, text=logo_text, font=('Segoe UI Emoji', 40), bg="#1e293b", fg="#06b6d4")
        logo_label.pack(side=tk.LEFT, padx=(0, 15))
        
        # Title container
        title_container = tk.Frame(left_frame, bg="#1e293b")
        title_container.pack(side=tk.LEFT)
        
        # App title with gradient-like effect
        title_label = tk.Label(title_container, text="MediSuite AI", font=('Segoe UI', 26, 'bold'), bg="#1e293b", fg="#f1f5f9")
        title_label.pack(anchor=tk.W)
        
        # Subtitle with accent color
        subtitle_label = tk.Label(title_container, text="Intelligent Medical Coding Platform", font=('Segoe UI', 12), bg="#1e293b", fg="#06b6d4")
        subtitle_label.pack(anchor=tk.W)
        
        # Reset button with modern styling
        self.reset_btn = tk.Button(
            inner_header,
            text="↻ Reset",
            font=('Segoe UI', 11, 'bold'),
            bg="#ef4444",
            fg="#ffffff",
            activebackground="#dc2626",
            activeforeground="#ffffff",
            relief=tk.FLAT,
            bd=0,
            padx=20,
            pady=10,
            cursor="hand2",
            command=self.reset_conversation
        )
        self.reset_btn.pack(side=tk.RIGHT)
        self.apply_button_hover_effect(self.reset_btn, "#ef4444", "#dc2626")
        
        # Neon-style bottom border
        separator = tk.Frame(header_frame, bg="#06b6d4", height=2)
        separator.pack(fill=tk.X)

    def create_chat_area(self):
        # Dark chat container with glow effect
        chat_container = tk.Frame(self.main_container, bg="#1e293b", bd=0, highlightthickness=2, highlightbackground="#475569")
        chat_container.pack(fill=tk.BOTH, expand=True, pady=(0, 25))
        
        # Add inner padding
        shadow_frame = tk.Frame(chat_container, bg="#1e293b", bd=0)
        shadow_frame.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)
        
        # Chat history with dark theme
        self.history = scrolledtext.ScrolledText(
            shadow_frame,
            wrap=tk.WORD,
            font=('Segoe UI', 11),
            bg="#0f172a",
            fg="#f1f5f9",
            height=15,  # Reduced from 24 to leave room for input on smaller screens
            state=tk.DISABLED,
            relief=tk.FLAT,
            bd=0,
            padx=15,
            pady=15,
            spacing1=5,
            spacing3=5,
            insertbackground="#06b6d4"
        )
        self.history.pack(fill=tk.BOTH, expand=True)
        
        # Neon-style scrollbar
        self.history.vbar.configure(troughcolor="#1e293b", background="#06b6d4", activebackground="#0891b2", width=12)

    def create_input_area(self):
        # Dark input container with glow
        input_frame = tk.Frame(self.main_container, bg="#1e293b", bd=0, highlightthickness=2, highlightbackground="#475569")
        input_frame.pack(fill=tk.X, pady=(0, 0), ipady=10)
        
        # Inner padding frame
        input_container = tk.Frame(input_frame, bg="#1e293b", bd=0)
        input_container.pack(fill=tk.X, expand=True, padx=20, pady=15)
        
        # Dark input field with glow effect
        self.input_var = tk.StringVar()
        self.input_entry = tk.Entry(
            input_container,
            textvariable=self.input_var,
            font=('Segoe UI', 13),
            bg="#334155",
            fg="#f1f5f9",
            relief=tk.FLAT,
            bd=0,
            highlightthickness=2,
            highlightbackground="#475569",
            highlightcolor="#06b6d4",
            insertbackground="#06b6d4"
        )
        self.input_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 15), ipady=14)
        self.input_entry.bind('<Return>', self.on_send)
        
        # Placeholder text
        self.input_entry.insert(0, "Type your message here...")
        self.input_entry.config(fg="#64748b")
        
        # Focus events
        self.input_entry.bind("<FocusIn>", self.on_entry_focus_in)
        self.input_entry.bind("<FocusOut>", self.on_entry_focus_out)
        
        # Button container
        button_container = tk.Frame(input_container, bg="#1e293b")
        button_container.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Send button with gradient-like effect
        self.send_btn = tk.Button(
            button_container,
            text="→ Send",
            font=('Segoe UI', 12, 'bold'),
            bg="#06b6d4",
            fg="#ffffff",
            activebackground="#0891b2",
            activeforeground="#ffffff",
            relief=tk.FLAT,
            bd=0,
            padx=25,
            pady=12,
            cursor="hand2",
            command=self.on_send
        )
        self.send_btn.pack(side=tk.LEFT, padx=(0, 10))
        self.apply_button_hover_effect(self.send_btn, "#06b6d4", "#0891b2")
        
        # Upload button with purple accent
        self.upload_btn = tk.Button(
            button_container,
            text="↑ Upload",
            font=('Segoe UI', 12, 'bold'),
            bg="#a855f7",
            fg="#ffffff",
            activebackground="#9333ea",
            activeforeground="#ffffff",
            relief=tk.FLAT,
            bd=0,
            padx=25,
            pady=12,
            cursor="hand2",
            command=self.on_upload
        )
        self.upload_btn.pack(side=tk.LEFT)
        self.apply_button_hover_effect(self.upload_btn, "#a855f7", "#9333ea")

    def create_status_bar(self):
        # Dark status bar with neon accent
        status_frame = tk.Frame(self.main_container, bg="#0f172a")
        status_frame.pack(fill=tk.X, side=tk.BOTTOM, pady=(20, 0))
        
        # Status indicator with glow
        self.status_text = tk.Label(
            status_frame, 
            text="● Online", 
            font=('Segoe UI', 11, 'bold'),
            bg="#0f172a",
            fg="#10b981"
        )
        self.status_text.pack(side=tk.LEFT)
        
        # Version info with accent
        version_text = tk.Label(
            status_frame, 
            text="v2.0 | Powered by AI", 
            font=('Segoe UI', 10),
            bg="#0f172a",
            fg="#64748b"
        )
        version_text.pack(side=tk.RIGHT)

    def apply_button_hover_effect(self, button, default_bg=None, hover_bg=None):
        def on_enter(e):
            if button["state"] != "disabled":
                if hover_bg:
                    button["bg"] = hover_bg
                else:
                    button["bg"] = "#059669" if button["text"] == "Send" else "#1d4ed8"
                
        def on_leave(e):
            if button["state"] != "disabled":
                if default_bg:
                    button["bg"] = default_bg
                else:
                    button["bg"] = "#10b981" if button["text"] == "Send" else "#2563eb"
                
        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)

    def on_entry_focus_in(self, event):
        if self.input_entry.get() == "Type your message here...":
            self.input_entry.delete(0, tk.END)
            self.input_entry.config(fg="#f1f5f9")

    def on_entry_focus_out(self, event):
        if not self.input_entry.get():
            self.input_entry.insert(0, "Type your message here...")
            self.input_entry.config(fg="#64748b")

    def animate_startup(self):
        # Simple fade-in effect for the main container
        self.main_container.update()
        
        # Start with transparent
        self.main_container.place_forget()
        
        # Gradually show the container
        def fade_in(alpha=0):
            if alpha < 1.0:
                alpha += 0.1
                # Simulate opacity with bg color
                self.root.update()
                self.root.after(50, lambda: fade_in(alpha))
            else:
                self.main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
                
        fade_in()

    def reset_conversation(self):
        # Ask for confirmation
        if messagebox.askyesno("Reset Conversation", "Are you sure you want to reset the conversation?"):
            # Clear chat history
            self.history.config(state=tk.NORMAL)
            self.history.delete(1.0, tk.END)
            self.history.config(state=tk.DISABLED)
            
            # Reset agent state (Fixed: reinitialize with LLM)
            api_key = os.getenv('MISTRAL_API_KEY', 'dummy-key-for-testing')
            llm = MistralImplementation(api_key=api_key)
            self.agent = MedicalCodingAgent(
                llm=llm,
                tesseract_cmd=r'C:\Program Files\Tesseract-OCR\tesseract.exe',
                poppler_path=r'C:\poppler\poppler-24.08.0\Library\bin'
            )
            self.agent.current_state = "greeting"
            
            # Reset conversation thread
            if self.conversation_thread and self.conversation_thread.is_alive():
                self.user_input_value = "exit"
                self.user_input_ready.set()
                self.conversation_thread.join(0.5)  # Wait a bit for thread to exit

                
            self.conversation_thread = None
            self.user_input_ready.clear()
            
            # Reset upload enabled flag
            self.upload_enabled = False
            
            # Update status
            self.status_text.config(text="Conversation reset")
            
            # Start new greeting
            self.start_greeting()
            
            # Show confirmation
            self.show_toast_notification("Conversation has been reset")

    def start_greeting(self):
        greeting = "Hello! I'm your AI medical coding assistant. I can help you code patient diagnoses and procedures, then generate insurance claims. Would you like to:\n\n1️⃣ Start with guided mode (I'll help you step by step)\n2️⃣ Use summary mode (provide all information at once)\n3️⃣ Upload a PDF/JPG document (I'll extract information from your document)"
        self.append_history("Assistant", greeting)

    def append_history(self, role, message):
        self.history.config(state=tk.NORMAL)
        
        if role == "User":
            # User message with cyan accent
            self.history.insert(tk.END, "\n", 'spacing')
            self.history.insert(tk.END, f"You  ", 'user_prefix')
            self.history.insert(tk.END, f"{message}\n", 'user_message')
        else:
            # Assistant message with purple accent
            self.history.insert(tk.END, "\n", 'spacing')
            self.history.insert(tk.END, f"🤖 AI  ", 'assistant_prefix')
            self.history.insert(tk.END, f"{message}\n", 'assistant_message')
            
        # Dark theme message styling
        self.history.tag_config('spacing', spacing1=8)
        self.history.tag_config('user_prefix', foreground='#06b6d4', font=('Segoe UI', 12, 'bold'))
        self.history.tag_config('user_message', foreground='#e2e8f0', font=('Segoe UI', 11), lmargin1=25, lmargin2=25, rmargin=25, spacing3=6, background='#1e293b')
        self.history.tag_config('assistant_prefix', foreground='#a855f7', font=('Segoe UI', 12, 'bold'))
        self.history.tag_config('assistant_message', foreground='#cbd5e1', font=('Segoe UI', 11), lmargin1=25, lmargin2=25, rmargin=25, spacing3=6)
        
        self.history.see(tk.END)
        self.history.config(state=tk.DISABLED)
        
        # Smooth scroll
        if role == "Assistant":
            self.root.update()

    def on_send(self, event=None):
        user_input = self.input_var.get().strip()
        if not user_input or user_input == "Type your message here...":
            return
            
        # Check for option 3 selection to enable upload button
        if "3" in user_input and not self.upload_enabled:
            self.upload_enabled = True
            self.status_text.config(text="Upload enabled")
            
        # Disable buttons temporarily
        self.send_btn.config(state=tk.DISABLED)
        
        self.append_history("User", user_input)
        self.input_var.set("")
        self.user_input_value = user_input
        self.user_input_ready.set()
        
        if not self.conversation_thread or not self.conversation_thread.is_alive():
            self.conversation_thread = threading.Thread(target=self.conversation_loop, daemon=True)
            self.conversation_thread.start()
        
        # Re-enable buttons after a short delay
        self.root.after(500, lambda: self.send_btn.config(state=tk.NORMAL))

    def on_upload(self):
        if not self.upload_enabled:
            self.show_toast_notification("Please select option 3 first to enable document upload")
            return
            
        file_path = filedialog.askopenfilename(
            title="Select Medical Document",
            filetypes=[
                ("Document Files", "*.pdf *.jpg *.jpeg *.png"),
                ("PDF Files", "*.pdf"),
                ("Image Files", "*.jpg *.jpeg *.png")
            ]
        )
        
        if file_path:
            # Disable buttons temporarily
            self.send_btn.config(state=tk.DISABLED)
            
            self.append_history("User", f"[Uploaded file: {os.path.basename(file_path)}]")
            self.user_input_value = file_path
            self.user_input_ready.set()
            
            if not self.conversation_thread or not self.conversation_thread.is_alive():
                self.conversation_thread = threading.Thread(target=self.conversation_loop, daemon=True)
                self.conversation_thread.start()
            
            # Re-enable buttons after a short delay
            self.root.after(500, lambda: self.send_btn.config(state=tk.NORMAL))

    def show_toast_notification(self, message):
        """Show a temporary toast notification"""
        # Create a toast frame
        toast_frame = tk.Frame(self.root, bg="#1e293b", bd=0)
        toast_frame.place(relx=0.5, rely=0.9, anchor=tk.CENTER)
        
        # Add message
        toast_label = tk.Label(
            toast_frame,
            text=message,
            font=('Segoe UI', 11),
            bg="#1e293b",
            fg="white",
            padx=15,
            pady=10
        )
        toast_label.pack()
        
        # Auto-dismiss after 3 seconds
        self.root.after(3000, toast_frame.destroy)

    def conversation_loop(self):
        while True:
            self.user_input_ready.wait()
            user_input = self.user_input_value
            self.user_input_ready.clear()
            
            if user_input.lower() in ["exit", "quit", "bye"]:
                self.append_history("Assistant", "Thank you for using the Medical Coding Assistant. Goodbye!")
                break
                
            self.agent.add_to_history("user", user_input)
            try:
                if self.agent.current_state == "collecting_patient_info":
                    self.collect_patient_info_gui(user_input)
                elif self.agent.current_state == "collecting_clinical_notes":
                    self.collect_clinical_notes_gui(user_input)
                elif self.agent.current_state == "confirming_codes":
                    self.confirm_codes_gui(user_input)
                elif self.agent.current_state == "reviewing_claim":
                    self.review_claim_gui(user_input)
                elif self.agent.current_state == "post_claim_menu":
                    self.handle_post_claim_menu_gui(user_input)
                elif self.agent.current_state == "collecting_summary":
                    self.collect_summary_gui(user_input)
                elif self.agent.current_state == "code_lookup":
                    self.code_lookup_gui(user_input)
                elif self.agent.current_state == "processing_document":
                    self.process_document_gui(user_input)
                else:
                    self.handle_default_conversation_gui(user_input)
            except Exception as e:
                self.append_history("Assistant", f"Sorry, I encountered an error: {str(e)}")

    # GUI wrappers for agent methods
    def collect_patient_info_gui(self, user_input):
        old_stdout = sys.stdout
        sys.stdout = self
        self.agent.collect_patient_info(user_input)
        sys.stdout = old_stdout

    def collect_clinical_notes_gui(self, user_input):
        old_stdout = sys.stdout
        sys.stdout = self
        self.agent.collect_clinical_notes(user_input)
        sys.stdout = old_stdout

    def confirm_codes_gui(self, user_input):
        old_stdout = sys.stdout
        sys.stdout = self
        self.agent.confirm_codes(user_input)
        sys.stdout = old_stdout

    def review_claim_gui(self, user_input):
        old_stdout = sys.stdout
        sys.stdout = self
        self.agent.review_claim(user_input)
        sys.stdout = old_stdout

    def handle_post_claim_menu_gui(self, user_input):
        old_stdout = sys.stdout
        sys.stdout = self
        self.agent.handle_post_claim_menu(user_input)
        
        # Check if a PDF was generated and offer to preview it
        if "claim" in user_input.lower() and any(word in user_input.lower() for word in ["generate", "create", "show", "view", "preview"]):
            # Look for generated PDF files in the current directory
            pdf_files = [f for f in os.listdir('.') if f.endswith('.pdf') and 'claim' in f.lower()]
            if pdf_files:
                # Sort by creation time, newest first
                pdf_files.sort(key=lambda x: os.path.getctime(x), reverse=True)
                newest_pdf = pdf_files[0]
                
                # Ask if user wants to preview the PDF
                self.show_pdf_preview_button(newest_pdf)
        
        sys.stdout = old_stdout

    def show_pdf_preview_button(self, pdf_path):
        """Show a button to preview the PDF"""
        # Create a frame for the preview button
        preview_frame = tk.Frame(self.main_container, bg="#f0f4f8", pady=10)
        preview_frame.pack(fill=tk.X)
        
        # Add a label
        preview_label = tk.Label(
            preview_frame,
            text="PDF claim form generated!",
            font=('Segoe UI', 12, 'bold'),
            bg="#f0f4f8",
            fg="#1e293b"
        )
        preview_label.pack(side=tk.LEFT, padx=10)
        
        # Add open with default viewer button
        open_btn = tk.Button(
            preview_frame,
            text="View PDF",
            font=('Segoe UI', 11, 'bold'),
            bg="#6366f1",  # Indigo
            fg="white",
            activebackground="#4f46e5",
            activeforeground="white",
            relief=tk.FLAT,
            bd=0,
            padx=15,
            pady=8,
            cursor="hand2",
            command=lambda: self.open_with_default_app(pdf_path)
        )
        open_btn.pack(side=tk.LEFT, padx=5)
        
        # Add hover effect
        self.apply_button_hover_effect(open_btn, "#6366f1", "#4f46e5")
    
    def open_with_default_app(self, file_path):
        """Open a file with the default system application"""
        try:
            if platform.system() == 'Darwin':  # macOS
                subprocess.call(('open', file_path))
            elif platform.system() == 'Windows':  # Windows
                os.startfile(file_path)
            else:  # Linux
                subprocess.call(('xdg-open', file_path))
                
            self.show_toast_notification(f"Opening {os.path.basename(file_path)} with default viewer")
        except Exception as e:
            self.show_toast_notification(f"Error opening file: {str(e)}")

    def collect_summary_gui(self, user_input):
        old_stdout = sys.stdout
        sys.stdout = self
        self.agent.collect_summary(user_input)
        sys.stdout = old_stdout

    def code_lookup_gui(self, user_input):
        old_stdout = sys.stdout
        sys.stdout = self
        self.agent.code_lookup(user_input)
        sys.stdout = old_stdout

    def process_document_gui(self, user_input):
        old_stdout = sys.stdout
        sys.stdout = self
        self.agent.process_document(user_input)
        sys.stdout = old_stdout

    def handle_default_conversation_gui(self, user_input):
        old_stdout = sys.stdout
        sys.stdout = self
        
        # Check for option 3 selection in default conversation handler
        if "3" in user_input and any(keyword in user_input.lower() for keyword in ["option", "upload", "document", "pdf", "jpg", "image"]):
            self.upload_enabled = True
            self.status_text.config(text="Upload enabled")
            
        self.agent.handle_default_conversation(user_input)
        sys.stdout = old_stdout

    # Redirect print to GUI
    def write(self, message):
        if message.strip():
            self.append_history("Assistant", message.strip())
    def flush(self):
        pass

def main():
    root = tk.Tk()
    # Set window minimum size
    root.minsize(900, 600)
    
    # Center window on screen
    window_width = 1000
    window_height = 700
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    
    # Ensure window doesn't exceed screen size
    if window_height > screen_height:
        window_height = screen_height - 100
    if window_width > screen_width:
        window_width = screen_width - 100
        
    center_x = int(screen_width/2 - window_width/2)
    center_y = int(screen_height/2 - window_height/2)
    
    # Use max() to ensure window decorations stay visible
    center_y = max(0, center_y - 20)
    
    root.geometry(f'{window_width}x{window_height}+{center_x}+{center_y}')
    
    app = MediSuiteGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()