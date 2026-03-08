# -*- coding: utf-8 -*-
import random
import tkinter as tk
from tkinter import messagebox
import time
import threading
import os
import json
from PIL import Image, ImageDraw
from datetime import datetime

# Game configuration
WORDS_EASY = ['python', 'hangman', 'computer', 'guitar', 'apple', 'tiger']
WORDS_MEDIUM = ['keyboard', 'display', 'monitor', 'programming', 'algorithm', 'database']
WORDS_HARD = ['synchronous', 'architecture', 'optimization', 'authentication', 'cryptography']

HINTS = {
    # Easy
    'python': 'Programming Language', 'hangman': 'Game', 'computer': 'Electronics/Device',
    'guitar': 'Musical Instrument', 'apple': 'Fruit', 'tiger': 'Wild Animal',
    # Medium
    'keyboard': 'Electronics/Device', 'display': 'Electronics/Device', 'monitor': 'Electronics/Device',
    'programming': 'Coding Activity', 'algorithm': 'Problem Solving', 'database': 'Data Storage',
    # Hard
    'synchronous': 'Timing Type', 'architecture': 'System Design', 'optimization': 'Improvement Process',
    'authentication': 'Security Verification', 'cryptography': 'Data Encryption'
}

LEADERBOARD_FILE = 'leaderboard.json'

class HangmanGame:
    def __init__(self, root):
        self.root = root
        self.root.title('HANGMAN - Professional Edition')
        
        # Get screen dimensions and set responsive size
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # Set window size to 85% of screen
        window_width = int(screen_width * 0.85)
        window_height = int(screen_height * 0.85)
        
        self.root.geometry(f'{window_width}x{window_height}')
        self.root.minsize(800, 600)  # Minimum size
        self.root.configure(bg='#1a1a1a')
        
        # Calculate responsive font sizes
        base_font_size = max(8, window_width // 100)
        self.title_font = ('Arial', base_font_size + 20, 'bold')
        self.subtitle_font = ('Arial', base_font_size + 8)
        self.button_font = ('Arial', base_font_size + 2, 'bold')
        self.text_font = ('Arial', base_font_size)
        self.word_font = ('Arial', base_font_size + 15, 'bold')
        
        # Game state
        self.difficulty = None
        self.word = ''
        self.guessed = []
        self.wrong = 0
        self.score = 0
        self.timer_seconds = 0
        self.timer_running = False
        self.hint_used = False
        self.game_over = False
        self.hint_button = None
        self.buttons = []
        
        # Hangman images
        self.hangman_images = self.generate_hangman_images()
        self.current_image = None
        
        self.show_start_menu()
    
    def generate_hangman_images(self):
        """Generate hangman images for each stage"""
        images = []
        for stage in range(7):
            img = Image.new('RGB', (200, 250), color='#1a1a1a')
            draw = ImageDraw.Draw(img)
            
            # Draw basic structure
            draw.line([(20, 230), (180, 230)], fill='#FF6347', width=3)  # Base
            draw.line([(40, 230), (40, 20)], fill='#FF6347', width=3)    # Pole
            draw.line([(40, 20), (130, 20)], fill='#FF6347', width=3)    # Top
            draw.line([(130, 20), (130, 50)], fill='#FF6347', width=2)   # Rope
            
            if stage >= 1:  # Head
                draw.ellipse([(110, 50), (150, 90)], outline='#FFD700', width=2)
            if stage >= 2:  # Body
                draw.line([(130, 90), (130, 150)], fill='#FFD700', width=2)
            if stage >= 3:  # Left Arm
                draw.line([(130, 110), (100, 130)], fill='#FFD700', width=2)
            if stage >= 4:  # Right Arm
                draw.line([(130, 110), (160, 130)], fill='#FFD700', width=2)
            if stage >= 5:  # Left Leg
                draw.line([(130, 150), (110, 180)], fill='#FFD700', width=2)
            if stage >= 6:  # Right Leg
                draw.line([(130, 150), (150, 180)], fill='#FFD700', width=2)
            
            images.append(img)
        
        return images
    
    def show_start_menu(self):
        """Display start menu with difficulty selection"""
        # Clear window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Title
        title = tk.Label(self.root, text='🎯 HANGMAN 🎯', 
                        font=self.title_font, fg='#FFD700', bg='#1a1a1a')
        title.pack(pady=30)
        
        # Subtitle
        subtitle = tk.Label(self.root, text='Professional Edition',
                           font=self.subtitle_font, fg='#87CEEB', bg='#1a1a1a')
        subtitle.pack(pady=10)
        
        # Difficulty frame
        frame = tk.Frame(self.root, bg='#1a1a1a')
        frame.pack(pady=30, expand=True)
        
        tk.Label(frame, text='Select Difficulty Level:', 
                font=('Arial', self.title_font[1] - 10, 'bold'), fg='#FFD700', bg='#1a1a1a').pack(pady=20)
        
        # Buttons in three columns (left, center, right)
        btn_frame = tk.Frame(frame, bg='#1a1a1a')
        btn_frame.pack(pady=20, expand=True)
        
        # Left column
        left_col = tk.Frame(btn_frame, bg='#1a1a1a')
        left_col.pack(side='left', padx=20)
        
        tk.Button(left_col, text='🟢 EASY', command=lambda: self.start_game('easy'),
                 font=('Arial', self.button_font[1] - 1, 'bold'), bg='#4CAF50', fg='white', 
                 padx=20, pady=15, width=18).pack(pady=10)
        
        tk.Label(left_col, text='6 words\n60 seconds', font=('Arial', 10), 
                fg='#87CEEB', bg='#1a1a1a', justify=tk.CENTER).pack()
        
        # Center column
        mid_col = tk.Frame(btn_frame, bg='#1a1a1a')
        mid_col.pack(side='left', padx=20)
        
        tk.Button(mid_col, text='🟡 MEDIUM', command=lambda: self.start_game('medium'),
                 font=('Arial', self.button_font[1] - 1, 'bold'), bg='#FF9800', fg='white',
                 padx=20, pady=15, width=18).pack(pady=10)
        
        tk.Label(mid_col, text='6 words\n45 seconds', font=('Arial', 10), 
                fg='#87CEEB', bg='#1a1a1a', justify=tk.CENTER).pack()
        
        # Right column
        right_col = tk.Frame(btn_frame, bg='#1a1a1a')
        right_col.pack(side='left', padx=20)
        
        tk.Button(right_col, text='🔴 HARD', command=lambda: self.start_game('hard'),
                 font=('Arial', self.button_font[1] - 1, 'bold'), bg='#F44336', fg='white',
                 padx=20, pady=15, width=18).pack(pady=10)
        
        tk.Label(right_col, text='5 words\n30 seconds', font=('Arial', 10), 
                fg='#87CEEB', bg='#1a1a1a', justify=tk.CENTER).pack()
        
        # Leaderboard button
        tk.Button(self.root, text='🏆 VIEW LEADERBOARD', command=self.show_leaderboard,
                 font=self.button_font, bg='#9C27B0', fg='white',
                 padx=20, pady=10, width=25).pack(pady=20)
    
    def start_game(self, difficulty):
        """Start game with selected difficulty"""
        self.difficulty = difficulty
        
        # Set game parameters based on difficulty
        if difficulty == 'easy':
            self.words = WORDS_EASY
            self.timer_seconds = 60
        elif difficulty == 'medium':
            self.words = WORDS_MEDIUM
            self.timer_seconds = 45
        else:  # hard
            self.words = WORDS_HARD
            self.timer_seconds = 30
        
        # Reset game state
        self.word = random.choice(self.words)
        self.guessed = []
        self.wrong = 0
        self.score = 0
        self.timer_running = False
        self.hint_used = False
        self.game_over = False
        self.category_label = None  # Will be set in show_game_ui
        
        # Show game UI
        self.show_game_ui()
        self.update_used_letters()
        self.start_timer()
    
    def show_game_ui(self):
        """Display main game interface"""
        # Clear window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Top bar
        top_frame = tk.Frame(self.root, bg='#1a1a1a')
        top_frame.pack(side='top', fill=tk.X, padx=10, pady=8)
        
        # Back button
        tk.Button(top_frame, text='← Back to Menu', command=self.back_to_menu,
                 font=('Arial', int(self.text_font[1])), bg='#555555', fg='white').pack(side='left', padx=5)
        
        # Title
        tk.Label(top_frame, text='🎯 HANGMAN 🎯',
                font=('Arial', int(self.title_font[1]) - 10, 'bold'), fg='#FFD700', bg='#1a1a1a').pack(side='left', expand=True)
        
        # Difficulty display
        diff_text = {'easy': '🟢 EASY', 'medium': '🟡 MEDIUM', 'hard': '🔴 HARD'}
        tk.Label(top_frame, text=diff_text[self.difficulty],
                font=('Arial', int(self.text_font[1]) + 2, 'bold'), fg='#FFD700', bg='#1a1a1a').pack(side='right', padx=5)
        
        # Info bar
        info_frame = tk.Frame(self.root, bg='#1a1a1a')
        info_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Score and Timer
        score_timer_frame = tk.Frame(info_frame, bg='#1a1a1a')
        score_timer_frame.pack()
        
        self.score_label = tk.Label(score_timer_frame, text='Score: 0',
                                   font=self.text_font, fg='#00FF00', bg='#1a1a1a')
        self.score_label.pack(side='left', padx=30)
        
        self.timer_label = tk.Label(score_timer_frame, text=f'Time: {self.timer_seconds}s',
                                   font=self.text_font, fg='#FF6347', bg='#1a1a1a')
        self.timer_label.pack(side='left', padx=30)
        
        # Word display
        self.word_label = tk.Label(self.root, text=self.get_display_word(),
                                  font=self.word_font, fg='#FFD700', bg='#1a1a1a')
        self.word_label.pack(pady=10)
        
        # Category display (for hint)
        self.category_label = tk.Label(self.root,
                                      text='💼 Category: Click HINT to see',
                                      font=('Arial', int(self.text_font[1]), 'bold'), 
                                      fg='#FFD700', bg='#1a1a1a', wraplength=700)
        self.category_label.pack(pady=5)
        
        # Hint button
        hint_frame = tk.Frame(self.root, bg='#1a1a1a')
        hint_frame.pack(pady=3)
        
        self.hint_button = tk.Button(hint_frame, text='💡 GET HINT (See Word Category)',
                                    command=self.show_hint, font=self.button_font,
                                    bg='#FF8C00', fg='white', padx=20, pady=8, width=35)
        self.hint_button.pack()
        
        # Used Letters display
        self.hint_label = tk.Label(self.root, 
                                  text='Used: —',
                                  font=('Arial', int(self.text_font[1]) - 1), 
                                  fg='#87CEEB', bg='#1a1a1a', wraplength=700, justify=tk.CENTER)
        self.hint_label.pack(pady=2)
        
        # Wrong count
        self.tries_label = tk.Label(self.root, text='Wrong: 0/6',
                                   font=self.text_font, fg='#FF6347', bg='#1a1a1a')
        self.tries_label.pack()
        
        # Result message
        self.result_label = tk.Label(self.root, text='',
                                    font=('Arial', int(self.text_font[1]) + 3, 'bold'), 
                                    fg='#00FF00', bg='#1a1a1a')
        self.result_label.pack(pady=8)
        
        # Main content frame
        content_frame = tk.Frame(self.root, bg='#1a1a1a')
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Left - Hangman image
        left_frame = tk.Frame(content_frame, bg='#1a1a1a')
        left_frame.pack(side='left', padx=10, fill=tk.BOTH, expand=True)
        
        tk.Label(left_frame, text='HANGMAN:',
                font=('Arial', int(self.text_font[1]) + 2, 'bold'), fg='#FFD700', bg='#1a1a1a').pack()
        
        self.image_label = tk.Label(left_frame, bg='#1a1a1a', width=20, height=12)
        self.image_label.pack(pady=10, expand=True, fill=tk.BOTH)
        self.update_hangman_image()
        
        # Right - Keyboard
        right_frame = tk.Frame(content_frame, bg='#1a1a1a')
        right_frame.pack(side='right', padx=10, fill=tk.BOTH, expand=True)
        
        tk.Label(right_frame, text='KEYBOARD:',
                font=('Arial', int(self.text_font[1]) + 2, 'bold'), fg='#FFD700', bg='#1a1a1a').pack()
        
        btn_container = tk.Frame(right_frame, bg='#1a1a1a')
        btn_container.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)
        
        btn_frame = tk.Frame(btn_container, bg='#333333')
        btn_frame.pack(expand=True, fill=tk.BOTH)
        
        self.buttons = []
        btn_width = max(3, int(self.text_font[1]) // 3)
        btn_font = ('Arial', max(7, int(self.text_font[1]) - 3), 'bold')
        
        for i, letter in enumerate('abcdefghijklmnopqrstuvwxyz'):
            btn = tk.Button(btn_frame, text=letter.upper(), width=btn_width,
                           font=btn_font, bg='#444444', fg='white',
                           command=lambda l=letter: self.guess_letter(l))
            btn.grid(row=i//7, column=i%7, padx=1, pady=1, sticky='nsew')
            self.buttons.append(btn)
        
        # Configure grid weights for responsive sizing
        for i in range(7):
            btn_frame.grid_columnconfigure(i, weight=1)
        for i in range(4):
            btn_frame.grid_rowconfigure(i, weight=1)
        
        # Bottom - New Game button (PROMINENT)
        bottom_frame = tk.Frame(self.root, bg='#1a1a1a')
        bottom_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Button(bottom_frame, text='🎮 NEW GAME',
                 command=lambda: self.start_game(self.difficulty),
                 font=('Arial', int(self.button_font[1]) + 2, 'bold'), 
                 bg='#4CAF50', fg='white', padx=20, pady=12, width=30).pack(expand=True)
    
    def get_display_word(self):
        """Get word with guessed letters and blanks"""
        return ' '.join([c.upper() if c in self.guessed else '_' for c in self.word])
    
    def guess_letter(self, letter):
        """Handle letter guess"""
        if self.game_over or letter in self.guessed:
            return
        
        self.guessed.append(letter)
        self.update_used_letters()
        
        if letter in self.word:
            self.score += 5
            self.score_label.config(text=f'Score: {self.score}')
            self.word_label.config(text=self.get_display_word())
        else:
            self.wrong += 1
            self.tries_label.config(text=f'Wrong: {self.wrong}/6')
            self.update_hangman_image()
        
        # Disable button
        for btn in self.buttons:
            if btn.cget('text') == letter.upper():
                btn.config(state='disabled')
                break
        
        # Check win/lose
        if all(c in self.guessed for c in self.word):
            self.end_game(True)
        elif self.wrong >= 6:
            self.end_game(False)
    
    def update_hangman_image(self):
        """Update hangman image"""
        from PIL import ImageTk
        
        stage = min(self.wrong, 6)
        img = self.hangman_images[stage]
        photo = ImageTk.PhotoImage(img)
        
        self.image_label.config(image=photo)
        self.image_label.image = photo
    
    def show_hint(self):
        """Show hint for current word in a popup"""
        if not self.hint_used:
            self.hint_used = True
            hint_text = HINTS.get(self.word, 'No hint available')
            
            # Update main screen with category
            self.category_label.config(text=f'💼 Category: {hint_text}', fg='#00FF00')
            
            # Show hint in popup window
            hint_window = tk.Toplevel(self.root)
            hint_window.title('💡 HINT')
            hint_window.geometry('400x150')
            hint_window.configure(bg='#1a1a1a')
            hint_window.grab_set()
            
            tk.Label(hint_window, text='Word Category/Type:',
                    font=('Arial', 12, 'bold'), fg='#FFD700', bg='#1a1a1a').pack(pady=10)
            
            tk.Label(hint_window, text=hint_text,
                    font=('Arial', 16, 'bold'), fg='#00FF00', bg='#1a1a1a').pack(pady=15)
            
            tk.Button(hint_window, text='Got it!', command=hint_window.destroy,
                     font=('Arial', 11, 'bold'), bg='#FF8C00', fg='white',
                     padx=20, pady=8).pack(pady=10)
            
            self.hint_button.config(state='disabled')
            self.update_used_letters()
    
    def update_used_letters(self):
        """Update display of used letters"""
        if self.guessed:
            used = ', '.join(sorted(self.guessed)).upper()
            self.hint_label.config(text=f'Used: {used}')
        else:
            self.hint_label.config(text='Used: —')
    
    def start_timer(self):
        """Start countdown timer"""
        self.timer_running = True
        
        def countdown():
            while self.timer_seconds > 0 and self.timer_running:
                self.timer_label.config(text=f'Time: {self.timer_seconds}s')
                time.sleep(1)
                self.timer_seconds -= 1
            
            if self.timer_seconds == 0 and self.timer_running and not self.game_over:
                self.end_game(False, timeout=True)
        
        threading.Thread(target=countdown, daemon=True).start()
    
    def end_game(self, won, timeout=False):
        """End game and handle results"""
        self.game_over = True
        self.timer_running = False
        
        if timeout:
            self.result_label.config(text='⏰ TIME UP! GAME OVER', fg='#FF6347')
        elif won:
            self.score += 20
            self.score_label.config(text=f'Score: {self.score}')
            self.result_label.config(text='🎉 YOU WIN! 🎉', fg='#00FF00')
        else:
            self.result_label.config(text=f'💀 YOU LOSE! Word: {self.word.upper()}', fg='#FF6347')
        
        # Disable all buttons
        for btn in self.buttons:
            btn.config(state='disabled')
        
        # Save score if won
        if won and not timeout:
            self.save_score()
    
    def save_score(self):
        """Save score to leaderboard"""
        player_name = self.get_player_name()
        if player_name:
            leaderboard = self.load_leaderboard()
            
            entry = {
                'name': player_name,
                'score': self.score,
                'difficulty': self.difficulty,
                'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            leaderboard.append(entry)
            leaderboard.sort(key=lambda x: x['score'], reverse=True)
            leaderboard = leaderboard[:100]  # Keep top 100
            
            with open(LEADERBOARD_FILE, 'w') as f:
                json.dump(leaderboard, f, indent=2)
            
            messagebox.showinfo('Success', f'Score saved! {player_name}: {self.score}')
    
    def get_player_name(self):
        """Get player name via dialog"""
        dialog = tk.Toplevel(self.root)
        dialog.title('Save Score')
        dialog.geometry('350x150')
        dialog.configure(bg='#1a1a1a')
        dialog.grab_set()
        
        tk.Label(dialog, text='Enter your name:', 
                font=('Arial', int(self.text_font[1]) + 1), fg='#FFD700', bg='#1a1a1a').pack(pady=10)
        
        entry = tk.Entry(dialog, font=('Arial', int(self.text_font[1])), width=25)
        entry.pack(pady=10)
        entry.focus()
        
        result = {'name': None}
        
        def save():
            name = entry.get().strip()
            if name:
                result['name'] = name
                dialog.destroy()
        
        tk.Button(dialog, text='Save', command=save,
                 font=self.button_font, bg='#4CAF50', fg='white', padx=20, pady=5).pack(pady=5)
        
        dialog.wait_window()
        return result['name']
    
    def load_leaderboard(self):
        """Load leaderboard from file"""
        if os.path.exists(LEADERBOARD_FILE):
            try:
                with open(LEADERBOARD_FILE, 'r') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def show_leaderboard(self):
        """Display leaderboard"""
        leaderboard = self.load_leaderboard()
        
        lb_window = tk.Toplevel(self.root)
        lb_window.title('Leaderboard - Top 20 Scores')
        
        # Get screen size for responsive window
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        lb_width = int(screen_width * 0.6)
        lb_height = int(screen_height * 0.7)
        
        lb_window.geometry(f'{lb_width}x{lb_height}')
        lb_window.configure(bg='#1a1a1a')
        
        # Title
        tk.Label(lb_window, text='🏆 TOP SCORES 🏆',
                font=self.title_font, fg='#FFD700', bg='#1a1a1a').pack(pady=10)
        
        # Text widget for leaderboard
        text = tk.Text(lb_window, font=('Courier', int(self.text_font[1]) - 1), 
                      bg='#222222', fg='#00FF00', wrap=tk.WORD)
        text.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        
        text.insert(tk.END, f"{'Rank':<6} {'Name':<20} {'Score':<10} {'Difficulty':<12} {'Date':<20}\n")
        text.insert(tk.END, "="*70 + "\n")
        
        if leaderboard:
            for i, entry in enumerate(leaderboard[:20], 1):
                line = f"{i:<6} {entry['name']:<20} {entry['score']:<10} {entry['difficulty']:<12} {entry['date']:<20}\n"
                text.insert(tk.END, line)
        else:
            text.insert(tk.END, "No scores yet! Be the first to play!\n")
        
        text.config(state='disabled')
        
        # Close button
        tk.Button(lb_window, text='Close', command=lb_window.destroy,
                 font=self.button_font, bg='#FF8C00', fg='white', padx=20, pady=5).pack(pady=10)
    
    def back_to_menu(self):
        """Go back to start menu"""
        self.timer_running = False
        self.show_start_menu()

# Main application
if __name__ == '__main__':
    root = tk.Tk()
    game = HangmanGame(root)
    root.mainloop()
