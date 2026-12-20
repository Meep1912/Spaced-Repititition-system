from tkinter import *
from tkinter import messagebox
from tkinter import ttk

from datetime import date
import datetime
import time as time

import Card_View 
import Add_Card_View
import Data
import Scheduler
import Stats
import Card_Types
import Media

from Theme import theme
from Theme import configure_styles



# ------------- Main Window configiration -------------------

mainwindow = Tk()
canvas = Canvas()
mainwindow.title("S.R.S")
mainwindow.geometry("900x580")
mainwindow.config(bg="white")

# when press esc draw decks view
mainwindow.bind("<Escape>",lambda event: decksbuttonpressed())



# --------------------------------------------------------------------------------
# ----------------------------- L O G I C ----------------------------------------
# --------------------------------------------------------------------------------



def decksbuttonpressed():
    clear_main_frame()
    decks_list_elements()
    heatmap()
    

def what_cards_need_to_be_reviewed(deck):

        def get_schedule_data(deck_data):
            cards_schedule_data= {}
            for card in deck_data:
                schedule_data = Data.get_file_data("schedule")[str(card)]
                cards_schedule_data[card] = schedule_data
            return cards_schedule_data
        
        def pick_new_cards(cards_schedule_data):
            brand_new_cards = []
            daily_new_card_limit = 10

            count = 0
            for card_id, card_schedule in cards_schedule_data.items():
                if count >= daily_new_card_limit:
                    break
                if card_schedule["Due"] == "0":
                    if card_schedule["Suspended"] == False:
                        brand_new_cards.append(card_id)
            
            return brand_new_cards
        
        def find_due_today_or_earlier(cards_schedule_data):

            cards_to_review = []
            
            daily_review_card_limit = 100
            
            count = 0

        
            for card_id, card_schedule in cards_schedule_data.items():
                if count >= daily_review_card_limit:
                    break
                if card_schedule["Due"] <= str(date.today()):
                    if card_schedule["Suspended"] == False:
                        cards_to_review.append(card_id)
                    
            return cards_to_review

    
        # get all the card IDs in the Deck
        deck_data = Data.get_file_data("decks")[deck]

        # for each of the cards in the deck. get the schedule data
        cards_schedule_data = get_schedule_data(deck_data)

        # pick brand_new_cards (ordered by card creation)
        brand_new_cards = pick_new_cards(cards_schedule_data)

        # find cards which are set to be reviewed today
        
        cards_to_review = find_due_today_or_earlier(cards_schedule_data)

        # combine new and to revise into list

        queue_of_cards = brand_new_cards + cards_to_review

        return brand_new_cards,cards_to_review, queue_of_cards

def get_card_data(current_card_being_reviewed):
        card_data = Data.get_file_data("card_data")[current_card_being_reviewed]
        front = card_data["Front"]
        back = card_data["Back"]
        type = card_data["Card_Type"]
        return front,back,type


# --------------------------------------------------------------------------------
# ----------------------------- D R A W I N G ------------------------------------
# --------------------------------------------------------------------------------


def clear_main_frame():
    for widget in mainwindow.winfo_children():
        if widget.winfo_class() != "Menu":
            widget.destroy()

# ----------------------------- Draw Sub-Menus ------------------------------------


def draw_deck_options(deck):

    
    def rename_deck(deck):
        
            # main window settings 
            rename_deck_view = Toplevel(mainwindow)
            rename_deck_view.title("Rename Deck")
            rename_deck_view.geometry("200x50")
        
            def validation(newname,originalname):
                decks_Data = Data.get_file_data("decks")
                if newname.isspace():
                    return 0
                elif newname == "":
                    return 0
                elif newname == originalname:
                    return 1
                elif newname in decks_Data.keys() and newname != originalname:
                    return 2
                else:
                    return newname 
        
            def reset_done(Deck_Entry,btn):
                btn.config(text="Rename Deck")

            def pressed_edit_deck_name(Deck_Entry, btn):
                
                New_Deck_Name = Deck_Entry.get()
        
                if validation(New_Deck_Name,deck) == 0:
                    Deck_Entry.config(text="Empty field")
                    rename_deck_view.after(250,reset_done,Deck_Entry)

                elif validation(New_Deck_Name,deck) == 1:
                    btn.config(text="Unchanged")
                    rename_deck_view.after(250,reset_done,Deck_Entry)

                elif validation(New_Deck_Name,deck) == 2:
                    btn.config(text="Deck already exists")
                    rename_deck_view.after(250,reset_done,Deck_Entry)

                else:
                    decks = Data.get_file_data("decks")
                    decks[New_Deck_Name] = decks.pop(deck)
                    Data.save_whole_dict("decks",decks)
                    btn.config(text="Added")
                    rename_deck_view.after(250,reset_done,(Deck_Entry,btn))

                    decksbuttonpressed()
        
        
            def draw_elements(rename_deck_view):
                
                Done_Button = ttk.Button(rename_deck_view, style="Body.TButton",
                        text="Rename_Deck",
                        command=lambda: pressed_edit_deck_name(Deck_Entry,Done_Button))

                Deck_Entry = ttk.Entry(rename_deck_view, style="Body.TEntry")

                Deck_Entry.insert(0,deck)         
                Done_Button.place(x=0,y=20)
                Deck_Entry.place(x=0,y=0)
            
        
            draw_elements(rename_deck_view)

    def confirmation(deck):
        cards = len(Data.get_file_data("decks")[deck])
        result = messagebox.askokcancel("Deleting deck with "+str(cards)+" cards","are you you want to delete this deck:"+deck,icon="warning")
        if result:
            Delete_Deck(deck)
            deck_options.destroy()
            decksbuttonpressed()

    def Delete_Deck(deck):
        
        # get card ids in deck
        card_IDs = Data.get_file_data("decks")[deck]
        # get schedule data
        schedule = Data.get_file_data("schedule")
        # get card data
        card_data = Data.get_file_data("card_data")
        
        for card in card_IDs:
            schedule.pop(card)
            card_data.pop(card)

        # delete the data in decks.json
        Data.delete_in_file("decks",deck)

        # save the new dictionarys which have the cards removed
        Data.save_whole_dict("card_data",card_data)
        Data.save_whole_dict("schedule",schedule)

    # main window settings 

    deck_options = Toplevel()
    deck_options.title((deck + " options"))
    deck_options.geometry("600x400")


    Delete_deck_btn = ttk.Button(deck_options,
                    text="Delete Deck",
                    style="Body.TButton",
                    command=lambda: confirmation(deck))

    rename_deck_btn = ttk.Button(deck_options,
                    text="Rename Deck",
                    style="Body.TButton",
                    command=lambda: rename_deck(deck))

    Delete_deck_btn.pack()
    rename_deck_btn.pack()

def Add_Deck_View():
    
    # main window settings 
    Add_Deck_view = Toplevel()
    Add_Deck_view.title("Add Deck")
    Add_Deck_view.geometry("200x50")

    def validation(name):
        if name.isspace():
            return 0
        elif name == "":
            return 0
        else:
            return name 

    def reset_done(button):
        button.config(text="Add Deck")

    def pressed_add_deck(Deck_Entry,button):
        
        New_Deck = {Deck_Entry.get(): []}

        if validation == 0:
            button.config(text="Empty field")
            Add_Deck_view.after(250,reset_done,button)
        else:
            Data.save_to_file("decks",New_Deck)
            button.config(text="Added")
            Add_Deck_view.after(250,reset_done,button)
            decksbuttonpressed()


    def draw_elements(Add_Deck_view):
        
        Title = ttk.Button(Add_Deck_view,
                      text="Add Deck",
                      style="Body.TButton",
                       command=lambda: pressed_add_deck(Deck_Entry, Title))
        
        Deck_Entry = ttk.Entry(Add_Deck_view,
                           style="Body.TEntry")
                      
        Title.place(x=0,y=20)
        Deck_Entry.place(x=0,y=0)
    

    draw_elements(Add_Deck_view)


def Help_View(selected_theme):
    
    # main window settings 
    Help_view_frame = Toplevel()
    Help_view_frame.title("Help")
    Help_view_frame.geometry("500x400")

    def Draw_Elements(selected_theme):

        # main text box which covers the whole frame
        text = Text(Help_view_frame,
                     wrap="word",
                     width=50,
                     height=10,
                     # styling
                     background = selected_theme["WidgetBackground"],
                     foreground= selected_theme["WidgetForeground"],
                     font=selected_theme["Font"],
                     insertbackground=selected_theme["Foreground"])
        text.pack()

        # scroll bar attatched to the text widget
        scroll = Scrollbar(Help_view_frame, command=text.yview)
        text.config(yscrollcommand=scroll.set)
        scroll.pack(side="right",fill="y")
        text.pack(side="left",fill="both",expand=True)

        # styling for hyperlinks for table of contents
        text.tag_config("link",
                        # styling
                        foreground=selected_theme["Selection"],
                        underline=True,
                        font=(selected_theme["Font"])) 
        
        # styling for headings/titles 
        text.tag_config("heading",
                        # styling
                        font=selected_theme["Title_Font"])
        
        sections = {
            "intro": ("Introduction", "S.R.S stands for Spaced Repetition System this software aims to help you forget less, how does it do that? It tries to predict when you are about to forget something and then reminds you at that estimated time."),
            "deck_making":("Creating your First Deck", "On the menu bar at the top of the screen, press the [Decks] button and then [Add Dec]. A window should appear containing a single entry box and a confirmation button. Fill the entry name with what you would like the deck to be called e.g. [Deck 1] and press the confirmation button. if the name is valid the window should close and a new deck should be added."),
            "card_making":("Creating your First Card", "Now that you have a deck you can start to fill it with cards,on the same menu bar  press [Add] > [Add Card] which should open a window with multiple entry boxes. The first two will be card type and deck. for now choose basic card type and the deck you just created. Below these should be text fields which you can fill in what ever you would on a physical flashcard. e.g. front: 1+1=?, back: 2. Then click the add card button at the bottom. tip: a good flashcard should be atomic i.e. one single concept or idea."),
            "reviewing":("Navigating to Review Cards","In order to test yourself on the card/s you just created close the add card window and return to the main one. Here you should see your named deck with an options button beside it. Pressing the deck will display an overview of that deck including how many new cards there are set to review and how many old cards need to be reviewed. If you would like to start studying (who ever wants to?) press [REVIEW!!], Its hard to miss. This should bring you into a study session for that particular deck."),
            "additional_reviewing_information":("Tips for Reviewing Cards", "when on the review screen you will see the front of a card. Look at the card. Try to recall what is written on the back/answer to the card. Flip the card over by either pressing space/enter (return) or by pressing [reveal] at the bottom of the screen. With the answer. Ask yourself did this match what you said before you flipped it? if no fail it (press 0 or press [fail]). If yes pass it (press 1 or [pass]). Hint: being honest in reviews saves you time later on. Also there is a big difference between recognition and recalling something. If you remember a card only when its flipped, you didn't remember it. extra: if you can halfway remember a card, fail it, so to summarise:\n\n1.) Try to recall the back of a card \n\n2.) Flip the card\n\n3.) Does the card match what I thought?\n\n4.) If no > fail, if yes > pass\n\n5.) Repeat until no more cards"),
            }
        
        def jump(mark):
            text.see(mark)
            text.yview(mark)

        text.insert("end","Contents\n","heading")

        # table of contents
        for mark, (title, body) in sections.items():
            tag = f"toc_{mark}"
            text.insert("end", title + "\n", ("link", tag))
            text.tag_bind(tag, "<Button-1>", lambda e, m=mark: jump(m))
            text.tag_bind(tag, "<Enter>", lambda e: text.config(cursor="hand2"))
            text.tag_bind(tag, "<Leave>", lambda e: text.config(cursor=""))

        text.insert("end", "\n")

        # main text
        for mark, (title, body) in sections.items():
            text.mark_set(mark, "end-1c")
            text.mark_gravity(mark, "left")
            text.insert("end", title + "\n", "heading")
            text.insert("end", body + "\n\n")
            
        # disable writing
        text.config(state="disabled")

    Draw_Elements(selected_theme)    



def User_Settings_View():

    def draw_elements(User_Settings_frame):

        fields = {} # dictionary to hold variables for getting entry values

        # Get Themes
        available_themes = []    
        for value in theme.keys(): # loop through keys in themes dictionary 
            available_themes.append(value) # add key to list

        # Label for themes
        themes_lbl = ttk.Label(User_Settings_frame,
            text="Themes",
            style="Body.TLabel")
        themes_lbl.pack(anchor=W)

        themes_entry_var = StringVar() # mirrors current string value selected in combobox

        # drop down select box 
        themes_entry = ttk.Combobox(User_Settings_frame,
            values=available_themes, # use theme list for combobox options
            style="Body.TCombobox", 
            state="readonly", # user cannot type in box
            textvariable=themes_entry_var # the text shown on the combobox is copied to this variable
            ) 

        
        themes_entry.pack(anchor=W)

        fields["Theme"] = themes_entry_var # add variable to dictionary so easy to read

        # Leech point label
        leechpoint_lbl = ttk.Label(
            User_Settings_frame,
            text="Leech Point",
            style="Body.TLabel")
        leechpoint_lbl.pack(anchor=W)

        # Leech point spinbox
        leechpoint_var = IntVar()  # mirrors current integer value selected in combobox
        leechpoint_entry = ttk.Spinbox(
            User_Settings_frame,
            from_=0, # min
            to=9999, # max
            style="Body.TSpinbox",
            state="readonly", # user cannot type in box
            textvariable=leechpoint_var # integer selected is copied to this variable
            )
        leechpoint_entry.pack(anchor=W)

        fields["Leech_Point"] = leechpoint_var # add variable to dictionary so easy to read



        # Suspend leeches label
        suspend_leeches_lbl = ttk.Label(
            User_Settings_frame,
            text="Suspend cards when they pass leechpoint",
            style="Body.TLabel")
        suspend_leeches_lbl.pack(anchor=W)

        # suspend leeches checkbutton
        suspend_leeches_var = IntVar() # mirrors current state of combobox
        suspend_leeches_entry = ttk.Checkbutton(User_Settings_frame,
            style="Body.TCheckbutton",
            variable=suspend_leeches_var # state of widget is copied to this variable
            )
        suspend_leeches_entry.pack(anchor=W)

        fields["Suspend_Leech"] = suspend_leeches_var # add variable to dictionary so easy to read

        # learning steps label
        learning_steps_lbl = ttk.Label(User_Settings_frame,
            text="Learning Steps",
            style="Body.TLabel",
            )
        learning_steps_lbl.pack(anchor=W)

        # learning steps combobox

        # Learning steps options
        available_learning_steps = ["1,3","1,2", "2,3", "1,2,4", "1,2,3"]

        learning_steps_var = StringVar() # mirrors current string value selected in combobox
        learning_steps_entry = ttk.Combobox(
            User_Settings_frame,
            values=available_learning_steps, # options are set to the list
            style="Body.TCombobox",
            state="readonly", # user cannot type in box
            textvariable=learning_steps_var # variable connected to widget 
            )
        learning_steps_entry.pack(anchor=W)

        fields["Learning_Steps"] = learning_steps_var # add variable to dictionary so easy to read

        # Hide rate buttons label
        hide_bar_in_review_lbl = ttk.Label(User_Settings_frame,
            text="Hide Buttons in review (use keybinds instead)",
            style="Body.TLabel")
        hide_bar_in_review_lbl.pack(anchor=W)

        # Tickbox for hiding rate buttons in review
        hide_bar_in_review_var = IntVar() # mirrors current state of combobox
        hide_bar_in_review_entry = ttk.Checkbutton(User_Settings_frame,
            style="Body.TCheckbutton",
            variable=hide_bar_in_review_var # connect variable to widget
            )
        hide_bar_in_review_entry.pack(anchor=W)

        fields["No_Review_Buttons"] = hide_bar_in_review_var # add var to dictionary for easy read




        # Hide interval
        hide_interval_in_review_lbl = ttk.Label(User_Settings_frame,
            text="Hide interval in review",
            style="Body.TLabel")
        hide_interval_in_review_lbl.pack(anchor=W)

        hide_interval_in_review_var = IntVar() # mirrors current state of combobox
        hide_interval_in_review_entry = ttk.Checkbutton(User_Settings_frame,
            style="Body.TCheckbutton",
            variable=hide_interval_in_review_var # connect variable to widget
            )
        hide_interval_in_review_entry.pack(anchor=W)

        fields["No_Interval_In_Review"] = hide_interval_in_review_var # add var to dictionary for easy read

        # Done button which writes data to file
        done_btn = ttk.Button(
            User_Settings_frame,
            text="DONE !",
            style="Body.TButton",
            command= lambda: done(fields)
        )
        done_btn.pack(anchor=W)

        # get current user data
        user_settings_data = Data.get_file_data("user_settings")

        # loads widgets with current settings data
        themes_entry_var.set(user_settings_data["Theme"])
        leechpoint_var.set(user_settings_data["Leech_Point"])
        learning_steps_var.set(user_settings_data["Learning_Steps"])
        suspend_leeches_var.set(user_settings_data["Suspend_Leech"])
        hide_bar_in_review_var.set(user_settings_data["No_Review_Buttons"])
        hide_interval_in_review_var.set(user_settings_data["No_Interval_In_Review"])


    def done(fields):

        def get_values(Entries):
            # get actual values from dictionary of reference variables 
            values = Entries.copy() # copy the dictionary 
            for Entry in Entries.keys(): # iterate through the keys
                    values[Entry] = Entries[Entry].get()  # get data
            return(values) # return data
        
        values = get_values(fields) # extract data from entries
        theme_ = theme[values["Theme"]]
        configure_styles(theme_) # set theme to selected theme
        mainwindow.config(bg=theme_["Background"]) # set main window to use selected theme
        Data.save_whole_dict("user_settings",values) # save the new data

        mainwindow.option_add("*Toplevel.background", theme_["Background"]) # subwindows of main use theme
        decksbuttonpressed() # reload main window elements



    # window config
    settings_frame = Toplevel()
    settings_frame.title("Settings")
    settings_frame.geometry("240x470")

    draw_elements(settings_frame)


def heatmap():

    def colour_gradient(count):
        def rgb_to_hex(r,g,b): return f"#{r:02x}{g:02x}{b:02x}" # format rgb as a hexadecimal string
    
        if count == 0: # if no reviews
            return(rgb_to_hex(189,189,189)) # grey
        else:
            # rgb goes from 0 - 255
            green = min(255,60+count*2) # base green of 60, plus 2 green per review
            return(rgb_to_hex(0,green,0)) # convert to hexadecimal

    def reveiws_in_day(date):
            all_stats = Data.get_file_data("stats") # fetch all stat data
            day_stats = all_stats.get(str(date),{}) # get stats logged at date
            return (len(day_stats)) # get amount of logs made


    def draw_days():

        TODAY = datetime.date.today() # todays date
        WEEKS = 53 # total week columns
        # Monday of the current week, then go back (weeks - 1) more weeks
        START = TODAY - datetime.timedelta(days=TODAY.weekday() + 7 * (WEEKS - 1)) # work out when the first day is

        SIZE = 12 # width and height of rectangles
        GAP = 2
        CELL = SIZE + GAP # unit size for each square plus gap

        heatmap_canvas = Canvas(mainwindow,width=(WEEKS+1)*CELL, height=7 * CELL) # create a canvas to draw the heatmap
    
        for i in range((TODAY - START).days + 1): # iterate through all days in year
            day = START + datetime.timedelta(days=i) # increment to the next day
            # column = week number, row = weekday
            column, row = divmod(i, 7)    # shifts by 1 (week) every 7 * (i/days)

            x1 = column * CELL + 1 # top left corner
            y1 = row * CELL + 1 # top left corner

            x2 = x1 + SIZE # bottom right corner with gap offset
            y2 = y1 + SIZE # bottom right corner with gap offset

            # create a rectangle for the day which is coloured according to how many reviews were done
            heatmap_canvas.create_rectangle(x1,y1,x2,y2, fill=colour_gradient(reveiws_in_day(day)), outline="")

        heatmap_canvas.place(x=100,y=400)


    draw_days()

# Draw menu bar at the top of the screen

def decks_window_buttons(mainwindow, selected_theme):


    def build_menubar(mainwindow, selected_theme):
        menubar = Menu(mainwindow, background=selected_theme["WidgetBackground"],foreground=selected_theme["WidgetForeground"])

        def make_menu(label):
            
            # Styling 
            m = Menu(menubar, tearoff=0)
            menubar.add_cascade(label=label, menu=m)
            return m

        # --- File ---
        file_menu = make_menu("File")
        file_menu.add_command(label="Import", command=None)
        file_menu.add_command(label="Export", command=None)

        # --- Edit ---
        edit_menu = make_menu("Edit")
        edit_menu.add_command(label="Card Types", command=lambda: Card_Types.Card_Types_View(mainwindow))
        edit_menu.add_command(label="Preferences",command=lambda: User_Settings_View())

        # --- Help ---
        help_menu = make_menu("Help")
        help_menu.add_command(label="Help", command=lambda: Help_View(selected_theme))

        # --- Decks ---
        decks_menu = make_menu("Decks")
        decks_menu.add_command(label="Decks", command=lambda: decksbuttonpressed())
        decks_menu.add_command(label="Add Deck", command=lambda: Add_Deck_View())

        # --- Add ---
        add_menu = make_menu("Add")
        add_menu.add_command(label="Add Card",
                            command=lambda: Add_Card_View.draw_add_card_menu())

        # --- View ---
        view_menu = make_menu("View")
        view_menu.add_command(label="View",
                            command=lambda: Card_View.open_card_view_menu())
        view_menu.add_command(label="Stats",
                            command=lambda: Stats.Open_stat_view(mainwindow))

        mainwindow.config(menu=menubar)

    build_menubar(mainwindow, selected_theme)
# List all the decks

def decks_list_elements():
    deck_list_from_file = Data.get_file_data("decks")
    
    MainButtons = []
    OptionButtons = []

    for deck in deck_list_from_file:

        m_btn = ttk.Button(mainwindow,
                    text=deck,
                    width=35,
                    style="Body.TButton",
                    command=lambda d=deck: draw_deck_overveiw(d))

        option_btn = ttk.Button(mainwindow,
                    text=". . .",
                    width=2,
                    style="Body.TButton",
                    command=lambda d=deck: draw_deck_options(d))

        MainButtons.append(m_btn)
        OptionButtons.append(option_btn)
    
    x_origin = 300
    initial_y_origin = 100
    counter = 0

    for element in range(0,len(MainButtons)):
        # draw all of users decks
        MainButtons[element].place(x=x_origin,y=counter+initial_y_origin)
        OptionButtons[element].place(x=x_origin+260,y=counter+initial_y_origin)
    
        counter += 45



# Preview before reveiwing

def draw_deck_overveiw(deck):

    #----------- Functions -------------------

    # clear frame

    clear_main_frame()
    
    brand_new_cards,cards_to_review, queue_of_cards = what_cards_need_to_be_reviewed(deck)

    # Key binds 

    mainwindow.bind("<Return>",lambda event: Review(queue_of_cards,deck).show_card())
    mainwindow.bind("<space>", lambda event: Review(queue_of_cards,deck).show_card())
    
    # -----------Elements instantination---------------
    

    brand_new_cards_lbl = ttk.Label(mainwindow,
                                    text=("New Cards: "+str(len(brand_new_cards))),
                                    style="Body.TLabel")
    
    cards_to_review_lbl = ttk.Label(mainwindow,
                                    text=("Cards To Reveiw: "+str(len(cards_to_review))),
                                    style="Body.TLabel")
    
    start_review_button = ttk.Button(mainwindow,
                                text="REVIEW ! !",
                                style="Body.TButton",
                                command=lambda: Review(queue_of_cards,deck).show_card(),)
    
    deck_label = ttk.Label(mainwindow,
                       text=deck,
                       style="Body.TLabel")

    # ----------placing elements---------------

    start_review_button.place(x=300,y=300)
    deck_label.place(x=0,y=0)
    brand_new_cards_lbl.place(x=100,y=100)
    cards_to_review_lbl.place(x=100,y=140)

# Main review logic

class Review:
    def __init__(self,queue,deck):
        self.queue = queue # queue of cards
        self.index = 0 # pointer of current location in queue
        self.deck = deck # deck reviewing 
        data = Data.get_file_data("user_settings") # get user settings
        self.HideButtons = data["No_Review_Buttons"] # is no review buttons toggled?
        self.HideInterval= data["No_Interval_In_Review"] # is no interval toggled?

    
    def card(self):
        # get current cardID in queue
        return self.queue[self.index] 
    card = property(card) # get value

    def show_card(self):
        # unbind show card keys
        mainwindow.unbind("<Return>")
        mainwindow.unbind("<space>")

        brand_new_cards,cards_to_review, queue_of_cards = what_cards_need_to_be_reviewed(self.deck)
        if self.index >= len(self.queue): # if at end of queue
            if len(queue_of_cards) == 0: # if no more cards due today
                self.finish() # show finish screen
                return # end
            else: # otherwise
                self.queue = queue_of_cards # create new queue
                self.index = 0 # reset pointer

        card_data = Data.get_file_data("card_data")[str(self.card)] # get data for current queue item (card)

        self.type = card_data["Card_Type"] # get type

        self.front = [] # list of front fields
        self.front_types = [] # list of front types (image/text)
        self.back = [] # list of back fields
        self.back_types = [] # list of back types (image/text)
        card_fields = Data.get_file_data("card_types")[self.type] # get the cards fields

        # make two lists of (fields data) 
        for field in card_fields.keys():# iterate through the cards fields
            location = card_fields[field][0] # is the card at front/back/both
            card_type = card_fields[field][1] # what media type is the card 
            value = card_data.get(field, "") # get the value the card has at that field
            if location == "Front" or location == "Both": # if the field is on the front or both sides
                self.front.append(value) # add the value held at that field to a list
                self.front_types.append(card_type) # add the type 
    
            elif location == "Back" or location == "Both": 
                self.back.append(value) 
                self.back_types.append(card_type)

        self.draw_front() # draw the front of the card


    def draw_front(self):
        clear_main_frame()
        # ----- key binds -----
        
        # clear previous binds
        
        mainwindow.unbind("<Key-1>")
        mainwindow.unbind("<Key-0>")
        
        # bind new 
                
        mainwindow.bind("<Return>", lambda event: self.draw_back())
        mainwindow.bind("<space>",  lambda event: self.draw_back())


        self.start = time.time() # start a timer

        #---------- Load elements ----------------


        content = ttk.Frame(mainwindow,style="Frame.TFrame") # frame to hold fields
        content.pack(expand=True) # pack the frame and let it cover as much as it can

        for i in range(0, len(self.front)): # iterate through data on the front of the card
            if self.front_types[i] == "Image": # if its an image type
                image = Media.find_media(self.front[i]) # find the image from the name
                fld = ttk.Label(content, image=image, justify="center",wraplength=400)# create a label with the image
                fld.image = image # stop image from being garbage collected
                fld.pack(expand=True)

            elif self.front_types[i] == "Text": # if its text
                # create a label displaying value
                fld = ttk.Label(content, text=self.front[i],style="Body.TLabel", justify="center",wraplength=400)
                fld.pack(expand=True)

        if self.HideButtons == 1: # if hide buttons is disabled

            Flip_btn = ttk.Button(mainwindow,
                    text="Reveal",
                    padding=(3,5),
                    style="Body.TButton",
                    command=self.draw_back)
            
            Flip_btn.pack(side="bottom")



    
    def draw_back(self, event=None):
        clear_main_frame()
        # --- key binds ----

        # clear previous keybinds

        mainwindow.unbind("<Return>")
        mainwindow.unbind("<space>")

        # bind new keybinds

        mainwindow.bind("<Key-1>",lambda event: self.rate(1))
        mainwindow.bind("<Key-0>",lambda event: self.rate(0))

        #---------- Load elements ----------------

        buttons_frame = ttk.Frame(mainwindow, style="Frame.TFrame")
        back_field_frame = ttk.Frame(mainwindow,style="Frame.TFrame")
        content = ttk.Frame(back_field_frame, style="Frame.TFrame")
        content.pack(expand=True)

        for i in range(0, len(self.back)):

            # check field type, if field type is "media"  run find_media
            if self.back_types[i] == "Image":
                image=Media.find_media(self.back[i])
                fld = ttk.Label(content, image=image, style="Body.TLabel", justify="center",wraplength=400)
                fld.image = image # stop image from being garbage collected
                fld.pack(pady=5)

            elif self.back_types[i] == "Text":
                fld = ttk.Label(content, text=self.back[i],style="Body.TLabel", justify="center",wraplength=400)
                fld.pack(pady=5)

        if self.HideButtons == 1: # if hide buttons is disabled

            pass_btn = ttk.Button(buttons_frame,
                text="Pass", style="Body.TButton", command=lambda: self.rate(1))
            fail_btn = ttk.Button(buttons_frame,
                text="Fail", style="Body.TButton", command=lambda: self.rate(0))
            buttons_frame.pack(anchor="s",side="bottom")
            pass_btn.pack(side="left", padx=5)
            fail_btn.pack(side="left", pady=5)

        if self.HideInterval == 0: # if hide interval is enabled
            card_schedule_data = Data.get_file_data("schedule")[str(self.card)]
            interval_ = card_schedule_data["Interval"]

            current_interval = ttk.Label(mainwindow,
                                    text=str(interval_)+" Days",
                                    style="Body.TLabel")
            current_interval.pack(side="bottom")

        back_field_frame.pack(fill="both",expand=True)
        

                                 
        #---------- Draw elements ----------------

        back_field_frame.pack(anchor="center", fill="both",expand=True)
        

    def rate(self, rating):

        # stop timer

        time_taken = time.time() - self.start

        # get existing card schedule data

        all_schedule_data = Data.get_file_data("schedule")
        card_schedule_data = Data.get_file_data("schedule")[str(self.card)]

        # split existing card schedule data

        Interval = card_schedule_data["Interval"]
        Ease = card_schedule_data["Ease"]
        Repeats = card_schedule_data["Repeats"]
        Lapses = card_schedule_data["Lapses"]
        LeechState = card_schedule_data["Leech"]
        SuspendState = card_schedule_data["Suspended"]


        new_schedule_data = Scheduler.schedule(Interval,Ease,Repeats,Lapses,LeechState,SuspendState,rating)
        
        all_schedule_data[str(self.card)] = new_schedule_data
        
        Data.save_to_file("schedule",all_schedule_data)
        

        # get old stats data
        all_stats = Data.get_file_data("stats")

        # get data for new stats entry
        time_of_day = datetime.datetime.now().strftime("%H:%M:%S")
        todays_date = datetime.date.today()
        todays_date = str(todays_date)
        all_stats.setdefault(todays_date, {})

        # build stats entry list    
        all_stats[todays_date].setdefault(str(self.card), []).append(
        [time_taken,
        rating, 
        time_of_day])

        # write new stats data
        Data.save_to_file("stats",all_stats)

        # pointer to next card
        self.index += 1

        # show the next card

        self.show_card()

    def finish(self):

        mainwindow.unbind("<Key-1>")
        mainwindow.unbind("<Key-0>")
        mainwindow.unbind("<Return>")
        mainwindow.unbind("<space>")

        clear_main_frame()

        Title = ttk.Label(mainwindow,
                        text="Complete",
                        style="Body.TLabel")
        Title.pack()
        # draw "review complete" screen


# Calling functions 

def main(mainwindow):
    Data.load_files_startup()
    # get preference
    user_settings_data = Data.get_file_data("user_settings")
    selected_theme = theme[user_settings_data["Theme"]]
    configure_styles(selected_theme)
    # set mainwindow background
    mainwindow.config(background=selected_theme["Background"])
    # set all frames background
    mainwindow.option_add("*Toplevel.background", selected_theme["Background"])
    decks_window_buttons(mainwindow,selected_theme)
    decks_list_elements()
    heatmap()
    
    mainwindow.mainloop()


main(mainwindow)
