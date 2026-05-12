#!/usr/bin/env python3
"""
Cosmic Notebook - A transparent black notebook with blue Comic Sans MS font
and a decorative frame with stars and flowers.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os

class CosmicNotebook:
    def __init__(self, root):
        self.root = root
        self.root.title("Cosmic Notebook")
        self.root.geometry("900x700")
        
        # Make window transparent and black
        self.root.configure(bg='black')
        self.root.attributes('-alpha', 0.85)  # 85% opacity
        
        # Current file path
        self.current_file = None
        
        # Setup UI
        self.setup_menu()
        self.setup_frame()
        self.setup_text_area()
        self.setup_status_bar()
        
    def setup_menu(self):
        """Create menu bar with file and edit options."""
        menubar = tk.Menu(self.root, bg='#1a1a2e', fg='#4a9eff', activebackground='#2a2a4e', activeforeground='#6ab0ff')
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0, bg='#1a1a2e', fg='#4a9eff', activebackground='#2a2a4e', activeforeground='#6ab0ff')
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New", command=self.new_file, accelerator="Ctrl+N")
        file_menu.add_command(label="Open", command=self.open_file, accelerator="Ctrl+O")
        file_menu.add_command(label="Save", command=self.save_file, accelerator="Ctrl+S")
        file_menu.add_command(label="Save As", command=self.save_file_as, accelerator="Ctrl+Shift+S")
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.exit_app, accelerator="Alt+F4")
        
        # Edit menu
        edit_menu = tk.Menu(menubar, tearoff=0, bg='#1a1a2e', fg='#4a9eff', activebackground='#2a2a4e', activeforeground='#6ab0ff')
        menubar.add_cascade(label="Edit", menu=edit_menu)
        edit_menu.add_command(label="Undo", command=self.undo, accelerator="Ctrl+Z")
        edit_menu.add_command(label="Redo", command=self.redo, accelerator="Ctrl+Y")
        edit_menu.add_separator()
        edit_menu.add_command(label="Cut", command=self.cut, accelerator="Ctrl+X")
        edit_menu.add_command(label="Copy", command=self.copy, accelerator="Ctrl+C")
        edit_menu.add_command(label="Paste", command=self.paste, accelerator="Ctrl+V")
        edit_menu.add_separator()
        edit_menu.add_command(label="Select All", command=self.select_all, accelerator="Ctrl+A")
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0, bg='#1a1a2e', fg='#4a9eff', activebackground='#2a2a4e', activeforeground='#6ab0ff')
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)
        
        # Keyboard shortcuts
        self.root.bind('<Control-n>', lambda e: self.new_file())
        self.root.bind('<Control-o>', lambda e: self.open_file())
        self.root.bind('<Control-s>', lambda e: self.save_file())
        self.root.bind('<Control-Shift-S>', lambda e: self.save_file_as())
        self.root.bind('<Control-z>', lambda e: self.undo())
        self.root.bind('<Control-y>', lambda e: self.redo())
        self.root.bind('<Control-x>', lambda e: self.cut())
        self.root.bind('<Control-c>', lambda e: self.copy())
        self.root.bind('<Control-v>', lambda e: self.paste())
        self.root.bind('<Control-a>', lambda e: self.select_all())
        
    def setup_frame(self):
        """Create the main frame with decorative border."""
        # Main container frame
        self.main_frame = tk.Frame(self.root, bg='black')
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Create canvas for decorative border
        self.canvas = tk.Canvas(self.main_frame, bg='black', highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Draw decorative frame with stars and flowers
        self.draw_decorative_frame()
        
        # Create text frame inside the decorative border
        self.text_frame = tk.Frame(self.canvas, bg='#0a0a1a')
        self.canvas.create_window(25, 25, anchor='nw', window=self.text_frame, 
                                  width=self.canvas.winfo_reqwidth()-50, 
                                  height=self.canvas.winfo_reqheight()-50)
        
        # Bind resize event
        self.canvas.bind('<Configure>', self.on_canvas_resize)
        
    def draw_decorative_frame(self):
        """Draw a decorative frame with stars and flowers."""
        canvas = self.canvas
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        
        if width < 100 or height < 100:
            width = 900
            height = 700
            
        # Border dimensions
        border_width = 40
        
        # Draw outer border line
        canvas.create_rectangle(5, 5, width-10, height-10, outline='#4a9eff', width=2)
        canvas.create_rectangle(8, 8, width-13, height-13, outline='#6ab0ff', width=1)
        
        # Colors
        star_color = '#ffd700'  # Gold
        flower_colors = ['#ff69b4', '#ff6347', '#dda0dd', '#98fb98', '#87ceeb']
        
        # Draw stars along the border
        star_size = 8
        spacing = 50
        
        # Top border stars
        for x in range(spacing, width - spacing, spacing):
            self.draw_star(canvas, x, 20, star_size, star_color)
            
        # Bottom border stars
        for x in range(spacing, width - spacing, spacing):
            self.draw_star(canvas, x, height - 20, star_size, star_color)
            
        # Left border stars
        for y in range(spacing + 20, height - spacing - 20, spacing):
            self.draw_star(canvas, 20, y, star_size, star_color)
            
        # Right border stars
        for y in range(spacing + 20, height - spacing - 20, spacing):
            self.draw_star(canvas, width - 20, y, star_size, star_color)
            
        # Draw flowers at corners and midpoints
        flower_size = 12
        
        # Corner flowers
        corners = [
            (30, 30), (width - 30, 30), 
            (30, height - 30), (width - 30, height - 30)
        ]
        
        for i, (x, y) in enumerate(corners):
            color = flower_colors[i % len(flower_colors)]
            self.draw_flower(canvas, x, y, flower_size, color)
            
        # Midpoint flowers
        midpoints = [
            (width // 2, 25),  # Top center
            (width // 2, height - 25),  # Bottom center
            (25, height // 2),  # Left center
            (width - 25, height // 2)  # Right center
        ]
        
        for i, (x, y) in enumerate(midpoints):
            color = flower_colors[(i + 2) % len(flower_colors)]
            self.draw_flower(canvas, x, y, flower_size, color)
            
        # Add small decorative stars between main stars
        small_spacing = spacing // 2
        for x in range(spacing // 2, width - spacing // 2, small_spacing):
            if x % spacing != 0:  # Skip positions where big stars are
                self.draw_star(canvas, x, 25, 4, '#87ceeb')
                self.draw_star(canvas, x, height - 25, 4, '#87ceeb')
                
        for y in range(spacing // 2 + 20, height - spacing // 2 - 20, small_spacing):
            if y % spacing != 20:  # Skip positions where big stars are
                self.draw_star(canvas, 25, y, 4, '#87ceeb')
                self.draw_star(canvas, width - 25, y, 4, '#87ceeb')
                
    def draw_star(self, canvas, x, y, size, color):
        """Draw a star shape."""
        points = []
        for i in range(5):
            # Outer point
            angle = i * 72 - 90
            outer_x = x + size * (0.5 + 0.5 * (1 if i == 0 else -1)) * (1 if i % 2 == 0 else 0.5)
            outer_y = y + size * 0.5
            points.extend([
                x + size * 1.0 * (0 if i == 0 else (-1)**i * 0.5),
                y + size * 1.0 * (-1 if i == 0 else 0.5)
            ])
        
        # Simplified star drawing using polygon
        star_points = []
        for i in range(10):
            angle = i * 36 - 90
            radius = size if i % 2 == 0 else size * 0.5
            import math
            px = x + radius * math.cos(math.radians(angle))
            py = y + radius * math.sin(math.radians(angle))
            star_points.extend([px, py])
            
        canvas.create_polygon(star_points, fill=color, outline=color)
        
    def draw_flower(self, canvas, x, y, size, color):
        """Draw a simple flower shape."""
        import math
        
        # Draw petals
        num_petals = 8
        for i in range(num_petals):
            angle = i * (360 / num_petals)
            petal_x = x + size * 0.7 * math.cos(math.radians(angle))
            petal_y = y + size * 0.7 * math.sin(math.radians(angle))
            canvas.create_oval(
                petal_x - size * 0.3, petal_y - size * 0.3,
                petal_x + size * 0.3, petal_y + size * 0.3,
                fill=color, outline=color
            )
            
        # Draw center
        canvas.create_oval(
            x - size * 0.25, y - size * 0.25,
            x + size * 0.25, y + size * 0.25,
            fill='#ffff00', outline='#ffff00'
        )
        
    def on_canvas_resize(self, event):
        """Handle canvas resize to redraw the decorative frame."""
        self.canvas.delete('all')
        self.draw_decorative_frame()
        
        # Reposition text frame
        if hasattr(self, 'text_frame'):
            self.canvas.create_window(25, 25, anchor='nw', window=self.text_frame,
                                      width=event.width - 50,
                                      height=event.height - 50)
        
    def setup_text_area(self):
        """Create the text editing area."""
        # Text widget with scrollbar
        self.text = tk.Text(
            self.text_frame,
            bg='#0a0a1a',
            fg='#4a9eff',
            insertbackground='#4a9eff',
            font=('Comic Sans MS', 14),
            wrap=tk.WORD,
            undo=True,
            autoseparators=True,
            maxundo=-1,
            selectbackground='#1a3a5c',
            selectforeground='#4a9eff',
            relief=tk.FLAT,
            padx=15,
            pady=15,
            spacing1=5,
            spacing2=3,
            spacing3=5
        )
        self.text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(self.text_frame, command=self.text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.text.config(yscrollcommand=scrollbar.set)
        
    def setup_status_bar(self):
        """Create status bar at the bottom."""
        self.status_bar = tk.Label(
            self.root,
            text="Ready | Lines: 0 | Characters: 0",
            bg='#1a1a2e',
            fg='#4a9eff',
            font=('Comic Sans MS', 10),
            anchor='w',
            padx=10
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Update status bar periodically
        self.update_status_bar()
        
    def update_status_bar(self):
        """Update the status bar with current stats."""
        try:
            content = self.text.get('1.0', tk.END)
            lines = content.count('\n')
            chars = len(content) - 1  # Exclude the trailing newline
            filename = os.path.basename(self.current_file) if self.current_file else "Untitled"
            self.status_bar.config(text=f"{filename} | Lines: {lines} | Characters: {chars}")
        except:
            pass
        self.root.after(1000, self.update_status_bar)
        
    # File operations
    def new_file(self):
        """Create a new file."""
        if self.maybe_save():
            self.text.delete('1.0', tk.END)
            self.current_file = None
            self.root.title("Cosmic Notebook - Untitled")
            
    def open_file(self):
        """Open an existing file."""
        if self.maybe_save():
            file_path = filedialog.askopenfilename(
                defaultextension=".txt",
                filetypes=[
                    ("Text Files", "*.txt"),
                    ("Python Files", "*.py"),
                    ("Markdown Files", "*.md"),
                    ("All Files", "*.*")
                ]
            )
            if file_path:
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    self.text.delete('1.0', tk.END)
                    self.text.insert('1.0', content)
                    self.current_file = file_path
                    self.root.title(f"Cosmic Notebook - {os.path.basename(file_path)}")
                except Exception as e:
                    messagebox.showerror("Error", f"Could not open file: {str(e)}")
                    
    def save_file(self):
        """Save the current file."""
        if self.current_file:
            try:
                content = self.text.get('1.0', tk.END)
                with open(self.current_file, 'w', encoding='utf-8') as f:
                    f.write(content)
                self.status_bar.config(text=f"Saved: {os.path.basename(self.current_file)}")
            except Exception as e:
                messagebox.showerror("Error", f"Could not save file: {str(e)}")
        else:
            self.save_file_as()
            
    def save_file_as(self):
        """Save the file with a new name."""
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[
                ("Text Files", "*.txt"),
                ("Python Files", "*.py"),
                ("Markdown Files", "*.md"),
                ("All Files", "*.*")
            ]
        )
        if file_path:
            self.current_file = file_path
            self.root.title(f"Cosmic Notebook - {os.path.basename(file_path)}")
            self.save_file()
            
    def maybe_save(self):
        """Prompt to save if there are unsaved changes."""
        # For simplicity, we always allow the operation
        # In a full implementation, you'd check for modifications
        return True
        
    def exit_app(self):
        """Exit the application."""
        if self.maybe_save():
            self.root.quit()
            
    # Edit operations
    def undo(self):
        """Undo the last action."""
        try:
            self.text.edit_undo()
        except:
            pass
            
    def redo(self):
        """Redo the last undone action."""
        try:
            self.text.edit_redo()
        except:
            pass
            
    def cut(self):
        """Cut selected text."""
        try:
            self.text.event_generate('<<Cut>>')
        except:
            pass
            
    def copy(self):
        """Copy selected text."""
        try:
            self.text.event_generate('<<Copy>>')
        except:
            pass
            
    def paste(self):
        """Paste text from clipboard."""
        try:
            self.text.event_generate('<<Paste>>')
        except:
            pass
            
    def select_all(self):
        """Select all text."""
        self.text.tag_add(tk.SEL, '1.0', tk.END)
        self.text.mark_set(tk.INSERT, '1.0')
        self.text.see(tk.INSERT)
        return 'break'
        
    def show_about(self):
        """Show about dialog."""
        messagebox.showinfo(
            "About Cosmic Notebook",
            "Cosmic Notebook v1.0\n\n"
            "A beautiful transparent notebook with:\n"
            "• Black transparent background\n"
            "• Blue Comic Sans MS font\n"
            "• Decorative frame with stars and flowers\n\n"
            "Features:\n"
            "• Create, open, and save files\n"
            "• Undo/Redo support\n"
            "• Cut, Copy, Paste\n"
            "• Select All\n\n"
            "Enjoy your cosmic writing experience! ✨🌸"
        )


def main():
    root = tk.Tk()
    
    # Set minimum window size
    root.minsize(600, 400)
    
    # Create and run the application
    app = CosmicNotebook(root)
    
    # Center the window
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    
    root.mainloop()


if __name__ == "__main__":
    main()
