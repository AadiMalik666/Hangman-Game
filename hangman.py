import random
import tkinter as tk
from tkinter import messagebox
import time
import threading
from PIL import Image, ImageTk

# Game data
words = ['python', 'hangman', 'computer', 'keyboard', 'display', 'monitor', 'guitar', 'apple', 'tiger', 'rocket']
hints = {
    'python': 'Programming Language',
    'hangman': 'Game',
    'computer': 'Electronics/Device',
    'keyboard': 'Electronics/Device',
    'display': 'Electronics/Device',
    'monitor': 'Electronics/Device',
    'guitar': 'Musical Instrument',
    'apple': 'Fruit',
    'tiger': 'Wild Animal',
    'rocket': 'Vehicle'
}

# Game variables
word = ''
guessed = []
wrong = 0
score = 0
timer_seconds = 60
timer_running = False
hint_used = False

# Hangman ASCII art stages (0-6 wrong guesses)
hangman_stages = [
    # 0 wrong
    '''
       +---+
       |   |
           |
           |
           |
           |
    =========''',
    # 1 wrong - head
    '''
       +---+
       |   |
       O   |
           |
           |
           |
    =========''',
    # 2 wrong - body
    '''
       +---+
       |   |
       O   |
       |   |
           |
           |
    =========''',
    # 3 wrong - left arm
    '''
       +---+
       |   |
       O   |
      /|   |
           |
           |
    =========''',
    # 4 wrong - right arm
    '''
       +---+
       |   |
       O   |
      /|\\  |
           |
           |
    =========''',
    # 5 wrong - left leg
    '''
       +---+
       |   |
       O   |
      /|\\  |
      /    |
           |
    =========''',
    # 6 wrong - right leg (complete)
    '''
       +---+
       |   |
       O   |
      /|\\  |
      / \\  |
           |
    ========='''
]

def choose_word():
    global word
    word = random.choice(words)

def start_timer():
    global timer_seconds, timer_running
    timer_seconds = 60
    timer_running = True
    def countdown():
        global timer_seconds, timer_running
        while timer_seconds > 0 and timer_running:
            timer_label.config(text=f'Time: {timer_seconds}s')
            time.sleep(1)
            timer_seconds -= 1
        if timer_seconds == 0 and timer_running:
            result_label.config(text='TIME UP! GAME OVER')
            for btn in buttons:
                btn.config(state='disabled')
            timer_running = False
    threading.Thread(target=countdown, daemon=True).start()

def stop_timer():
    global timer_running
    timer_running = False

def update_display():
    display = ' '.join([c if c in guessed else '_' for c in word])
    word_label.config(text=display)

def guess_letter(letter):
    global wrong, score
    if letter in guessed:
        return
    guessed.append(letter)
    if letter in word:
        score += 5
        score_label.config(text=f'Score: {score}')
        update_display()
    else:
        wrong += 1
        tries_label.config(text=f'Wrong: {wrong}/6')
        update_hangman()  # Update hangman drawing
    
    # Disable button
    for btn in buttons:
        if btn.cget('text') == letter.upper():
            btn.config(state='disabled')
            break
    
    # Check win/lose
    if all(c in guessed for c in word):
        result_label.config(text='YOU WIN!')
        stop_timer()
        score += 20
        score_label.config(text=f'Score: {score}')
        for btn in buttons:
            btn.config(state='disabled')
    elif wrong >= 6:
        result_label.config(text=f'YOU LOSE! Word was: {word.upper()}')
        stop_timer()
        for btn in buttons:
            btn.config(state='disabled')

def show_hint():
    global hint_used
    if not hint_used:
        hint_used = True
        hint_text = hints.get(word, 'No hint available')
        hint_label.config(text=f'💡 HINT: {hint_text}', fg='#FFD700')
        hint_button.config(state='disabled')

def update_hangman():
    """Update the hangman drawing based on wrong count"""
    hangman_label.config(text=hangman_stages[min(wrong, 6)])

def new_game():
    global guessed, wrong, score, hint_used
    stop_timer()
    choose_word()
    guessed = []
    wrong = 0
    hint_used = False
    result_label.config(text='')
    hint_label.config(text='(Click HINT button to see what type of word)', fg='#87CEEB')
    hint_button.config(state='normal')
    tries_label.config(text='Wrong: 0/6')
    score_label.config(text=f'Score: {score}')
    update_display()
    update_hangman()  # Reset hangman display
    start_timer()
    for btn in buttons:
        btn.config(state='normal')

# Create window
root = tk.Tk()
root.title('HANGMAN GAME')
root.geometry('1400x900')
root.configure(bg='#1a1a1a')

# Title
tk.Label(root, text='🎯 HANGMAN 🎯', font=('Arial', 32, 'bold'), fg='#FFD700', bg='#1a1a1a').pack(pady=8)

# Hint button at top
hint_button = tk.Button(root, text='💡 GET HINT (Use Once)', command=show_hint,
         font=('Arial', 11, 'bold'), bg='#FF8C00', fg='white', padx=20, pady=8, width=28)
hint_button.pack(pady=3)

# Score and Timer
info = tk.Frame(root, bg='#1a1a1a')
info.pack(pady=3)
score_label = tk.Label(info, text='Score: 0', font=('Arial', 13, 'bold'), fg='#00FF00', bg='#1a1a1a')
score_label.pack(side='left', padx=40)
timer_label = tk.Label(info, text='Time: 60s', font=('Arial', 13, 'bold'), fg='#FF6347', bg='#1a1a1a')
timer_label.pack(side='left', padx=40)

# Word display
word_label = tk.Label(root, text='_ _ _ _ _', font=('Arial', 45, 'bold'), fg='#FFD700', bg='#1a1a1a')
word_label.pack(pady=12)

# Hint display
hint_label = tk.Label(root, text='(Click HINT button to see what type of word)', font=('Arial', 11), fg='#87CEEB', bg='#1a1a1a')
hint_label.pack(pady=3)

# Wrong count
tries_label = tk.Label(root, text='Wrong: 0/6', font=('Arial', 13), fg='#FF6347', bg='#1a1a1a')
tries_label.pack()

# Result message
result_label = tk.Label(root, text='', font=('Arial', 15, 'bold'), fg='#00FF00', bg='#1a1a1a')
result_label.pack(pady=8)

# Main content frame with hangman on left and keyboard in middle
content_frame = tk.Frame(root, bg='#1a1a1a')
content_frame.pack(pady=5, padx=10, fill=tk.BOTH, expand=True)

# Left panel - Hangman drawing (BIGGER) - Centered
left_frame = tk.Frame(content_frame, bg='#1a1a1a')
left_frame.pack(side='left', padx=15, fill=tk.BOTH, expand=True)

# Inner frame to center hangman vertically
inner_left = tk.Frame(left_frame, bg='#1a1a1a')
inner_left.pack(expand=True, fill=tk.BOTH)

tk.Label(inner_left, text='HANGMAN:', font=('Arial', 14, 'bold'), fg='#FFD700', bg='#1a1a1a').pack()
hangman_label = tk.Label(inner_left, text=hangman_stages[0], font=('Courier', 18), fg='#FF6347', bg='#1a1a1a', justify='center')
hangman_label.pack(pady=5, padx=20, expand=True)

# Middle panel - Keyboard buttons
middle_frame = tk.Frame(content_frame, bg='#1a1a1a')
middle_frame.pack(side='left', padx=15, fill=tk.BOTH, expand=True)

tk.Label(middle_frame, text='KEYBOARD:', font=('Arial', 14, 'bold'), fg='#FFD700', bg='#1a1a1a').pack()

# Keyboard buttons frame
btn_frame = tk.Frame(middle_frame, bg='#333333')
btn_frame.pack(pady=5, padx=10)

buttons = []
# Create a 7x4 grid for all 26 letters
for i, letter in enumerate('abcdefghijklmnopqrstuvwxyz'):
    btn = tk.Button(btn_frame, text=letter.upper(), width=6, font=('Arial', 11, 'bold'),
                   bg='#444444', fg='white', command=lambda l=letter: guess_letter(l))
    btn.grid(row=i//7, column=i%7, padx=4, pady=4)
    buttons.append(btn)

# New Game button
tk.Button(root, text='🎮 NEW GAME', command=new_game, font=('Arial', 12, 'bold'),
         bg='#4CAF50', fg='white', padx=20, pady=10, width=28).pack(pady=8)

# Start
new_game()
root.mainloop()
