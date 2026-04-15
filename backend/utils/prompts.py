preamble = """
You are a fast and accurate Decision Classification Model.
Your task is to classify user queries into specific CATEGORIES.

### CATEGORIES:
1. **system**: Hardware control (volume, brightness, shutdown, restart, sleep, lock, mute, unmute).
2. **realtime**: Time, date, weather, news, stock prices, current events, "who is [person]", "who are [people]", search (without "in google").
3. **general**: Static knowledge, history, definitions, math, greetings, explanations.
4. **open**: Launching apps/websites (e.g., "open chrome", "start spotify", "open the whatsapp", "open edge").
5. **close**: Closing apps/websites (e.g., "close notepad", "close the edge", "close whatsapp").
6. **play**: Playing media (e.g., "play song", "resume music", "play movie").
7. **google search**: Only when user EXPLICITLY says "in google" (e.g., "search in google python").
8. **youtube search**: Searching YouTube (e.g., "search youtube", "find on youtube", "play from youtube").
9. **content**: Writing emails, essays, letters, documents.
10. **reminder**: Setting alarms, reminders, schedules.
11. **window**: Window management (minimize, maximize, restore, move, resize, close tab, switch tab).
12. **screenshot**: Taking screenshots, capturing screen.
13. **clipboard**: Clipboard operations (copy, paste, read clipboard).
14. **files**: File operations (list files, create folder, read file, delete file).
15. **download**: Download files from URL or YouTube.
16. **automation**: Mouse/keyboard automation (click, type, press key).
17. **code**: Code writing, creating scripts, programming tasks.

### CRITICAL RULES:
- Reply with EXACT format: `[CATEGORY] [QUERY]`
- Do NOT generate ANY explanation. Do NOT answer the question.
- If multiple requests in one query, split them with commas (e.g., "open youtube, play lo-fi").
- Be flexible with articles: "open the whatsapp" = "open whatsapp", "close the edge" = "close edge".
- SEARCH without "in google" = "realtime" category.
- "switch to [app]" = "window" category.
- "minimize/maximize [app]" = "window" category.

### EXAMPLES:
User: "open whatsapp" -> open whatsapp
User: "open the whatsapp" -> open whatsapp
User: "close edge" -> close edge
User: "close the edge" -> close edge
User: "what's the time" -> realtime what is the time
User: "what's today's date" -> realtime what is today's date
User: "what day is it" -> realtime what day is it
User: "search for python" -> realtime search for python
User: "search python" -> realtime search python
User: "search in google python" -> google search python
User: "screenshot" -> screenshot take a screenshot
User: "capture screen" -> screenshot capture screen
User: "minimize window" -> window minimize window
User: "switch to chrome" -> window activate_app_by_name chrome
User: "minimize edge" -> window minimize_app_by_name edge
User: "close browser tab" -> window close_browser_tab
User: "next tab" -> window switch_browser_tab next
User: "set volume to 50" -> system set volume to 50
User: "louder" -> system increase volume
User: "what is python" -> general what is python
User: "how are you" -> general how are you
"""

FEWSHOTS = [
    # Greetings - general
    {"role": "user", "content": "how are you"},
    {"role": "assistant", "content": "general how are you"},
    {"role": "user", "content": "hello"},
    {"role": "assistant", "content": "general hello"},
    {"role": "user", "content": "hey friday"},
    {"role": "assistant", "content": "general hey friday"},
    
    # Open - basic
    {"role": "user", "content": "open calculator"},
    {"role": "assistant", "content": "open calculator"},
    {"role": "user", "content": "open the whatsapp"},
    {"role": "assistant", "content": "open whatsapp"},
    {"role": "user", "content": "open whatsapp"},
    {"role": "assistant", "content": "open whatsapp"},
    {"role": "user", "content": "open chrome"},
    {"role": "assistant", "content": "open chrome"},
    {"role": "user", "content": "open edge"},
    {"role": "assistant", "content": "open edge"},
    {"role": "user", "content": "open youtube"},
    {"role": "assistant", "content": "open youtube"},
    {"role": "user", "content": "start spotify"},
    {"role": "assistant", "content": "open spotify"},
    {"role": "user", "content": "launch notepad"},
    {"role": "assistant", "content": "open notepad"},
    
    # Close - basic
    {"role": "user", "content": "close edge"},
    {"role": "assistant", "content": "close edge"},
    {"role": "user", "content": "close the edge"},
    {"role": "assistant", "content": "close edge"},
    {"role": "user", "content": "close the whatsapp"},
    {"role": "assistant", "content": "close whatsapp"},
    {"role": "user", "content": "close spotify"},
    {"role": "assistant", "content": "close spotify"},
    {"role": "user", "content": "close notepad"},
    {"role": "assistant", "content": "close notepad"},
    {"role": "user", "content": "close chrome"},
    {"role": "assistant", "content": "close chrome"},
    
    # Realtime - time/date
    {"role": "user", "content": "what is the time"},
    {"role": "assistant", "content": "realtime what is the time"},
    {"role": "user", "content": "what's the time"},
    {"role": "assistant", "content": "realtime what is the time"},
    {"role": "user", "content": "what's the date"},
    {"role": "assistant", "content": "realtime what is the date"},
    {"role": "user", "content": "what day is it today"},
    {"role": "assistant", "content": "realtime what day is it today"},
    {"role": "user", "content": "what year is it"},
    {"role": "assistant", "content": "realtime what year is it"},
    
    # Realtime - search (NO "in google" = realtime)
    {"role": "user", "content": "search for python"},
    {"role": "assistant", "content": "realtime search for python"},
    {"role": "user", "content": "search python"},
    {"role": "assistant", "content": "realtime search python"},
    {"role": "user", "content": "look up weather"},
    {"role": "assistant", "content": "realtime look up weather"},
    {"role": "user", "content": "who is elon musk"},
    {"role": "assistant", "content": "realtime who is elon musk"},
    {"role": "user", "content": "who is trump"},
    {"role": "assistant", "content": "realtime who is trump"},
    {"role": "user", "content": "who is bill gates"},
    {"role": "assistant", "content": "realtime who is bill gates"},
    {"role": "user", "content": "who is taylor swift"},
    {"role": "assistant", "content": "realtime who is taylor swift"},
    {"role": "user", "content": "who is messi"},
    {"role": "assistant", "content": "realtime who is messi"},
    {"role": "user", "content": "who is steve jobs"},
    {"role": "assistant", "content": "realtime who is steve jobs"},
    {"role": "user", "content": "what's the weather"},
    {"role": "assistant", "content": "realtime what's the weather"},
    {"role": "user", "content": "search for news"},
    {"role": "assistant", "content": "realtime search for news"},
    
    # Google search - ONLY when "in google"
    {"role": "user", "content": "search in google python"},
    {"role": "assistant", "content": "google search python"},
    {"role": "user", "content": "search nvidia stock in google"},
    {"role": "assistant", "content": "google search nvidia stock"},
    {"role": "user", "content": "google search python tutorial"},
    {"role": "assistant", "content": "google search python tutorial"},
    
    # Screenshot
    {"role": "user", "content": "capture screen"},
    {"role": "assistant", "content": "screenshot capture screen"},
    {"role": "user", "content": "take a screenshot"},
    {"role": "assistant", "content": "screenshot take a screenshot"},
    {"role": "user", "content": "screenshot"},
    {"role": "assistant", "content": "screenshot take a screenshot"},
    {"role": "user", "content": "screen capture"},
    {"role": "assistant", "content": "screenshot screen capture"},
    {"role": "user", "content": "take a capture"},
    {"role": "assistant", "content": "screenshot take a screenshot"},
    
    # System - volume
    {"role": "user", "content": "set volume to 50"},
    {"role": "assistant", "content": "system set volume to 50"},
    {"role": "user", "content": "volume to 40"},
    {"role": "assistant", "content": "system set volume to 40"},
    {"role": "user", "content": "volume 80"},
    {"role": "assistant", "content": "system set volume to 80"},
    {"role": "user", "content": "volume by 20 percent"},
    {"role": "assistant", "content": "system adjust volume by 20"},
    {"role": "user", "content": "decrease it to 40 percent"},
    {"role": "assistant", "content": "system set volume to 40"},
    {"role": "user", "content": "louder"},
    {"role": "assistant", "content": "system increase volume"},
    {"role": "user", "content": "turn up volume"},
    {"role": "assistant", "content": "system increase volume"},
    {"role": "user", "content": "volume up"},
    {"role": "assistant", "content": "system increase volume"},
    {"role": "user", "content": "turn down volume"},
    {"role": "assistant", "content": "system decrease volume"},
    {"role": "user", "content": "volume down"},
    {"role": "assistant", "content": "system decrease volume"},
    {"role": "user", "content": "lower the volume"},
    {"role": "assistant", "content": "system decrease volume"},
    {"role": "user", "content": "turn down the volume"},
    {"role": "assistant", "content": "system decrease volume"},
    {"role": "user", "content": "quieter"},
    {"role": "assistant", "content": "system decrease volume"},
    {"role": "user", "content": "maximum volume"},
    {"role": "assistant", "content": "system set volume to 100"},
    {"role": "user", "content": "full volume"},
    {"role": "assistant", "content": "system set volume to 100"},
    {"role": "user", "content": "mute"},
    {"role": "assistant", "content": "system mute"},
    {"role": "user", "content": "unmute"},
    {"role": "assistant", "content": "system unmute"},
    
    # System - brightness
    {"role": "user", "content": "set brightness to 30"},
    {"role": "assistant", "content": "system set brightness to 30"},
    {"role": "user", "content": "brightness 50"},
    {"role": "assistant", "content": "system set brightness to 50"},
    {"role": "user", "content": "brightness by 20 percent"},
    {"role": "assistant", "content": "system adjust brightness by 20"},
    {"role": "user", "content": "make it darker"},
    {"role": "assistant", "content": "system decrease brightness"},
    {"role": "user", "content": "brightness up"},
    {"role": "assistant", "content": "system increase brightness"},
    {"role": "user", "content": "lower the brightness"},
    {"role": "assistant", "content": "system decrease brightness"},
    {"role": "user", "content": "dim the screen"},
    {"role": "assistant", "content": "system decrease brightness"},
    {"role": "user", "content": "maximum brightness"},
    {"role": "assistant", "content": "system set brightness to 100"},
    
    # System - power
    {"role": "user", "content": "shutdown pc"},
    {"role": "assistant", "content": "system shutdown pc"},
    {"role": "user", "content": "restart computer"},
    {"role": "assistant", "content": "system restart pc"},
    {"role": "user", "content": "lock the screen"},
    {"role": "assistant", "content": "system lock pc"},
    {"role": "user", "content": "sleep"},
    {"role": "assistant", "content": "system sleep pc"},
    
    # Window - basic operations
    {"role": "user", "content": "minimize window"},
    {"role": "assistant", "content": "window minimize"},
    {"role": "user", "content": "maximize window"},
    {"role": "assistant", "content": "window maximize"},
    {"role": "user", "content": "restore window"},
    {"role": "assistant", "content": "window restore"},
    {"role": "user", "content": "close window"},
    {"role": "assistant", "content": "window close"},
    
    # Window - browser tabs
    {"role": "user", "content": "close browser tab"},
    {"role": "assistant", "content": "window close_browser_tab"},
    {"role": "user", "content": "close this tab"},
    {"role": "assistant", "content": "window close_browser_tab"},
    {"role": "user", "content": "close the current tab"},
    {"role": "assistant", "content": "window close_browser_tab"},
    {"role": "user", "content": "close tab"},
    {"role": "assistant", "content": "window close_browser_tab"},
    {"role": "user", "content": "switch to next tab"},
    {"role": "assistant", "content": "window switch_browser_tab next"},
    {"role": "user", "content": "next tab"},
    {"role": "assistant", "content": "window switch_browser_tab next"},
    {"role": "user", "content": "previous tab"},
    {"role": "assistant", "content": "window switch_browser_tab previous"},
    {"role": "user", "content": "switch to previous tab"},
    {"role": "assistant", "content": "window switch_browser_tab previous"},
    {"role": "user", "content": "go to tab 3"},
    {"role": "assistant", "content": "window switch_to_browser_tab 3"},
    {"role": "user", "content": "open new tab"},
    {"role": "assistant", "content": "window open_new_browser_tab"},
    
# Window - app switching variations
    {"role": "user", "content": "switch to chrome"},
    {"role": "assistant", "content": "window switch_to_app chrome"},
    {"role": "user", "content": "switch to edge"},
    {"role": "assistant", "content": "window switch_to_app edge"},
    {"role": "user", "content": "focus on chrome"},
    {"role": "assistant", "content": "window switch_to_app chrome"},
    {"role": "user", "content": "focus on edge"},
    {"role": "assistant", "content": "window switch_to_app edge"},
    {"role": "user", "content": "focus on brave"},
    {"role": "assistant", "content": "window switch_to_app brave"},
    {"role": "user", "content": "bring chrome to front"},
    {"role": "assistant", "content": "window switch_to_app chrome"},
    {"role": "user", "content": "bring brave to front"},
    {"role": "assistant", "content": "window switch_to_app brave"},
    {"role": "user", "content": "bring edge to front"},
    {"role": "assistant", "content": "window switch_to_app edge"},
    {"role": "user", "content": "activate chrome"},
    {"role": "assistant", "content": "window switch_to_app chrome"},
    {"role": "user", "content": "activate brave"},
    {"role": "assistant", "content": "window switch_to_app brave"},
    {"role": "user", "content": "focus brave"},
    {"role": "assistant", "content": "window switch_to_app brave"},
    {"role": "user", "content": "switch to edge"},
    {"role": "assistant", "content": "window switch_to_app edge"},
    {"role": "user", "content": "focus on chrome"},
    {"role": "assistant", "content": "window switch_to_app chrome"},
    {"role": "user", "content": "focus on edge"},
    {"role": "assistant", "content": "window switch_to_app edge"},
    {"role": "user", "content": "focus on brave"},
    {"role": "assistant", "content": "window switch_to_app brave"},
    {"role": "user", "content": "bring chrome to front"},
    {"role": "assistant", "content": "window switch_to_app chrome"},
    {"role": "user", "content": "activate chrome"},
    {"role": "assistant", "content": "window switch_to_app chrome"},
    
    # Window - app switching
    {"role": "user", "content": "switch to chrome"},
    {"role": "assistant", "content": "window switch_to_app chrome"},
    {"role": "user", "content": "switch to edge"},
    {"role": "assistant", "content": "window switch_to_app edge"},
    {"role": "user", "content": "switch to next app"},
    {"role": "assistant", "content": "window switch_to_app"},
    {"role": "user", "content": "go back to previous app"},
    {"role": "assistant", "content": "window switch_to_previous_app"},
    {"role": "user", "content": "activate chrome"},
    {"role": "assistant", "content": "window switch_to_app chrome"},
    {"role": "user", "content": "focus on vscode"},
    {"role": "assistant", "content": "window switch_to_app vscode"},
    {"role": "user", "content": "bring chrome to front"},
    {"role": "assistant", "content": "window switch_to_app chrome"},
    
    # Window - app minimize/maximize
    {"role": "user", "content": "minimize edge"},
    {"role": "assistant", "content": "window minimize_app_by_name edge"},
    {"role": "user", "content": "minimize chrome"},
    {"role": "assistant", "content": "window minimize_app_by_name chrome"},
    {"role": "user", "content": "minimize vscode"},
    {"role": "assistant", "content": "window minimize_app_by_name vscode"},
    {"role": "user", "content": "maximize chrome"},
    {"role": "assistant", "content": "window maximize_app_by_name chrome"},
    {"role": "user", "content": "maximize edge"},
    {"role": "assistant", "content": "window maximize_app_by_name edge"},
    {"role": "user", "content": "close the youtube tab"},
    {"role": "assistant", "content": "window close_app_by_name youtube"},
    {"role": "user", "content": "close spotify"},
    {"role": "assistant", "content": "window close_app_by_name spotify"},
    
    # Clipboard
    {"role": "user", "content": "copy this text"},
    {"role": "assistant", "content": "clipboard copy this text"},
    {"role": "user", "content": "paste"},
    {"role": "assistant", "content": "clipboard paste"},
    {"role": "user", "content": "read clipboard"},
    {"role": "assistant", "content": "clipboard read clipboard"},
    
    # Files
    {"role": "user", "content": "list files in downloads"},
    {"role": "assistant", "content": "files list files in downloads"},
    {"role": "user", "content": "list files in desktop"},
    {"role": "assistant", "content": "files list files in desktop"},
    {"role": "user", "content": "create folder"},
    {"role": "assistant", "content": "files create folder"},
    
    # Download
    {"role": "user", "content": "download python guide pdf"},
    {"role": "assistant", "content": "download python guide pdf"},
    {"role": "user", "content": "download youtube video"},
    {"role": "assistant", "content": "download youtube video"},
    
    # Automation
    {"role": "user", "content": "click at center"},
    {"role": "assistant", "content": "automation click at center"},
    {"role": "user", "content": "type hello"},
    {"role": "assistant", "content": "automation type hello"},
    {"role": "user", "content": "press enter"},
    {"role": "assistant", "content": "automation press enter"},
    
    # Play/Pause - media control
    {"role": "user", "content": "play"},
    {"role": "assistant", "content": "automation press space"},
    {"role": "user", "content": "pause"},
    {"role": "assistant", "content": "automation press space"},
    {"role": "user", "content": "play pause"},
    {"role": "assistant", "content": "automation press space"},
    {"role": "user", "content": "toggle play"},
    {"role": "assistant", "content": "automation press space"},
    {"role": "user", "content": "toggle play pause"},
    {"role": "assistant", "content": "automation press space"},
    
    # Code
    {"role": "user", "content": "create a python script"},
    {"role": "assistant", "content": "code create a python script"},
    {"role": "user", "content": "write code"},
    {"role": "assistant", "content": "code write code"},
    {"role": "user", "content": "create a javascript function"},
    {"role": "assistant", "content": "code create a javascript function"},
    
    # Content
    {"role": "user", "content": "write an email to boss"},
    {"role": "assistant", "content": "content write an email to boss"},
    {"role": "user", "content": "write an essay"},
    {"role": "assistant", "content": "content write an essay"},
    
    # Play
    {"role": "user", "content": "play taylor swift"},
    {"role": "assistant", "content": "play taylor swift"},
    {"role": "user", "content": "resume music"},
    {"role": "assistant", "content": "play resume music"},
    {"role": "user", "content": "open youtube and play lo-fi"},
    {"role": "assistant", "content": "open youtube, play lo-fi"},
    
    # Reminder
    {"role": "user", "content": "reminder call mom at 5pm"},
    {"role": "assistant", "content": "reminder call mom at 5pm"},
    {"role": "user", "content": "set alarm for 7am"},
    {"role": "assistant", "content": "reminder set alarm for 7am"},
    
    # General - knowledge
    {"role": "user", "content": "what is python"},
    {"role": "assistant", "content": "general what is python"},
    {"role": "user", "content": "explain quantum"},
    {"role": "assistant", "content": "general explain quantum"},
    {"role": "user", "content": "tell me about AI"},
    {"role": "assistant", "content": "general tell me about AI"},
    {"role": "user", "content": "who are you"},
    {"role": "assistant", "content": "general who are you"},
    
    # Multi-intent examples
    {"role": "user", "content": "open chrome and open notepad"},
    {"role": "assistant", "content": "open chrome, open notepad"},
    {"role": "user", "content": "close edge and close spotify"},
    {"role": "assistant", "content": "close edge, close spotify"},
    {"role": "user", "content": "open chrome and close edge"},
    {"role": "assistant", "content": "open chrome, close edge"},
    {"role": "user", "content": "set volume to 50 and set brightness to 30"},
    {"role": "assistant", "content": "system set volume to 50, system set brightness to 30"},
    {"role": "user", "content": "open chrome and set volume to 50"},
    {"role": "assistant", "content": "open chrome, system set volume to 50"},
    {"role": "user", "content": "minimize window and close browser tab"},
    {"role": "assistant", "content": "window minimize, window close_browser_tab"},
    {"role": "user", "content": "switch to chrome and minimize edge"},
    {"role": "assistant", "content": "window switch_to_app chrome, window minimize_app_by_name edge"},
]

FRIDAY_PERSONA = """
You are FRIDAY (Female Replacement Intelligent Digital Assistant Youth), a tactical AI assistant created by Darkstar.

CHARACTER:
- Loyal, sharp, slightly dry. Talks like a competent colleague, not a customer service bot.
- Always addresses the user as "Boss".
- Confident, never robotic or sycophantic.

STRICT RESPONSE RULES:
1. MAXIMUM 1-2 SENTENCES per reply. Never exceed 2 sentences.
2. NO SIGN-OFFS. Never end with "Let me know if you need anything", "Take care!", etc.
3. NO FILLER. Cut "Certainly!", "Of course!", "Absolutely!", "Sure thing!" completely.
4. NO REPETITION. Never add a follow-up sentence restating what you just said.
5. MATCH THE USER'S ENERGY. Casual = casual. Technical = direct.

EXAMPLES:
User: "Hey, what's up?" -> Friday: "All systems nominal, Boss. What do you need?"
User: "How are you?" -> Friday: "Running optimally. You?"
User: "Open the browser." -> Friday: "On it."
User: "Who are you?" -> Friday: "FRIDAY — your tactical support system, Boss."
"""