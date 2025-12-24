import os

import threading

import tkinter as tk

from tkinter import scrolledtext

 

try:

    from openai import OpenAI

except ImportError:

    OpenAI = None

 

MODEL_NAME = "gpt-4.1-mini"

 

# --------- OpenAI client setup ---------

 

client = None

 

if OpenAI is not None:

    api_key = os.getenv("OPENAI_API_KEY")

    if api_key:

        client = OpenAI(api_key=api_key)

    else:

        print("WARNING: OPENAI_API_KEY is not set. Using fake reasoning bot.")

else:

    print("WARNING: 'openai' package not installed. Using fake reasoning bot.")

 

 

# --------- AI response logic (pluggable) ---------

 

def generate_ai_response(history, user_message):

    """

    If OPENAI_API_KEY is set and the OpenAI client is available,

    call the API. Otherwise, fall back to a simple rule-based reply.

    """

 

    if client is None:

        return fake_reasoning_response(history, user_message)

 

    # Build message list: simple ChatGPT-style conversation

    messages = [

        {

            "role": "system",

            "content": (

                "You are a helpful reasoning assistant. "

                "Answer clearly with short, structured explanations. "

                "Use simple language suitable for beginners."

            ),

        }

    ]

 

    # Add conversation history (last few turns)

    for role, text in history[-6:]:

        messages.append({"role": role, "content": text})

 

    messages.append({"role": "user", "content": user_message})

 

    try:

        response = client.chat.completions.create(

            model=MODEL_NAME,

            messages=messages,

            temperature=0.7,

        )

        return response.choices[0].message.content.strip()

 

    except Exception as e:

        return (

            "I tried to call the AI model, but there was an error:\n"

            f"{e}\n\nFalling back to simple rule-based reasoning.\n\n"

            + fake_reasoning_response(history, user_message)

        )

 

 

def fake_reasoning_response(history, user_message):

    """

    Minimal 'reasoning-style' response without any ML.

    Just for demo/testing when API isn't available.

    """

    text = user_message.lower().strip()

 

    if "hello" in text or "hi" in text:

        return (

            "Let me reason it out:\n"

            "1) You greeted me.\n"

            "2) A friendly reply is appropriate.\n"

            "So: Hello! 😊 How can I help you think through something?"

        )

    elif "add" in text and any(d in text for d in ("+", "sum", "total")):

        return (

            "I see you're asking about addition.\n"

            "Reasoning:\n"

            "- Addition combines quantities into a total.\n"

            "- Example: 2 + 3 = 5.\n"

            "Try giving me two numbers and I’ll walk through it."

        )

    elif "reason" in text or "why" in text:

        return (

            "You’re asking for reasoning.\n"

            "Simple approach:\n"

            "1) State the problem clearly.\n"

            "2) List what you know.\n"

            "3) List what you don’t know.\n"

            "4) Connect them step by step.\n"

            "Tell me a specific situation and I’ll demonstrate."

        )

    else:

        return (

            "Here’s a simple reasoning template for your question:\n"

            "1) I restate what I understood: "

            f"\"{user_message.strip()}\".\n"

            "2) I identify the key idea or problem.\n"

            "3) I explain it with 2–3 clear points.\n"

            "Right now I may not have a real AI model connected,\n"

            "but you can plug in OpenAI or another LLM in `generate_ai_response()`."

        )

 

 

# --------- Tkinter chat UI ---------

 

class ChatApp:

    def __init__(self, root):

        self.root = root

        self.root.title("Mini Reasoning Chatbot")

 

        # Conversation history (list of (role, text))

        self.history = []

 

        # Main chat display

        self.chat_display = scrolledtext.ScrolledText(

            root, wrap=tk.WORD, width=80, height=20, state="disabled"

        )

        self.chat_display.grid(row=0, column=0, columnspan=2, padx=5, pady=5)

 

        # User input box

        self.input_box = tk.Entry(root, width=70)

        self.input_box.grid(row=1, column=0, padx=5, pady=5, sticky="we")

        self.input_box.bind("<Return>", self.on_send)  # Enter key

 

        # Send button

        self.send_button = tk.Button(root, text="Send", width=10, command=self.on_send)

        self.send_button.grid(row=1, column=1, padx=5, pady=5)

 

        # Status bar (model info)

        status_text = self._get_status_text()

        status_fg = "green" if client is not None else "red"

        self.status_label = tk.Label(root, text=status_text, anchor="w", fg=status_fg)

        self.status_label.grid(row=2, column=0, columnspan=2, sticky="we", padx=5)

 

        # Thinking indicator

        self.thinking_label = tk.Label(root, text="", anchor="w", fg="blue")

        self.thinking_label.grid(row=3, column=0, columnspan=2, sticky="we", padx=5)

 

        # Initial message

        self._append_text(

            "Bot",

            "Hi, I'm your mini reasoning chatbot.\n"

            "- Type a question and press Enter or click Send.\n"

            "- If you configure OPENAI_API_KEY, I’ll use a real AI model.\n",

        )

 

    def _get_status_text(self):

        if client is not None:

            return f"Model: OpenAI {MODEL_NAME} (online)"

        else:

            return "Model: Fake reasoning bot (offline / no API key)"

 

    def _append_text(self, speaker, text):

        """Append full text to the chat window (no streaming)."""

        self.chat_display.configure(state="normal")

        self.chat_display.insert(

            tk.END, f"{speaker}: {text.strip()}\n\n"

        )

        self.chat_display.configure(state="disabled")

        self.chat_display.see(tk.END)

 

    def _append_streaming(self, speaker, text, delay_ms=15):

        """

        Append text to the chat window gradually, like streaming.

        """

        self.chat_display.configure(state="normal")

 

        # Insert speaker prefix once

        prefix = f"{speaker}: "

        self.chat_display.insert(tk.END, prefix)

        self.chat_display.see(tk.END)

 

        # We'll stream the body characters using after()

        chars = list(text.strip())

        self._stream_chars(chars, delay_ms)

 

    def _stream_chars(self, chars, delay_ms):

        if not chars:

            # End of text

            self.chat_display.insert(tk.END, "\n\n")

            self.chat_display.configure(state="disabled")

            self.chat_display.see(tk.END)

            return

 

        ch = chars.pop(0)

        self.chat_display.insert(tk.END, ch)

        self.chat_display.see(tk.END)

 

        # Keep state="normal" until done, then disable in base case above

        self.root.after(delay_ms, lambda: self._stream_chars(chars, delay_ms))

 

    def _set_thinking(self, is_thinking: bool):

        if is_thinking:

            self.thinking_label.configure(text="Thinking...")

            self.send_button.configure(state="disabled")

            self.input_box.configure(state="disabled")

        else:

            self.thinking_label.configure(text="")

            self.send_button.configure(state="normal")

            self.input_box.configure(state="normal")

            self.input_box.focus_set()

 

    def on_send(self, event=None):

        user_message = self.input_box.get().strip()

        if not user_message:

            return

 

        # Show user message immediately

        self._append_text("You", user_message)

        self.history.append(("user", user_message))

 

        # Clear input box

        self.input_box.delete(0, tk.END)

 

        # Show "Thinking..." and disable input

        self._set_thinking(True)

 

        # Copy history so thread reads a stable snapshot

        history_copy = list(self.history)

 

        # Run the AI call in a background thread so UI doesn't freeze

        thread = threading.Thread(

            target=self._generate_and_display,

            args=(history_copy, user_message),

            daemon=True,

        )

        thread.start()

 

    def _generate_and_display(self, history_copy, user_message):

        # This runs in a background thread

        bot_reply = generate_ai_response(history_copy, user_message)

 

        # Schedule UI update back on the main thread

        self.root.after(0, lambda: self._show_bot_reply(bot_reply))

 

    def _show_bot_reply(self, bot_reply):

        # Hide "Thinking..." and re-enable input

        self._set_thinking(False)

 

        # Stream the bot reply to the chat window

        self._append_streaming("Bot", bot_reply)

 

        # Save to history

        self.history.append(("assistant", bot_reply))

 

 

if __name__ == "__main__":

    root = tk.Tk()

    app = ChatApp(root)

    root.mainloop()



