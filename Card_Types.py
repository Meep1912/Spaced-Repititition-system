import Data
from tkinter import *
from tkinter import messagebox, simpledialog
from tkinter import ttk

def Card_Types_View(mainwindow):
    global front_entry, back_entry

    # window config
    window = Toplevel(mainwindow)
    window.title("Card Types")
    window.geometry("700x460")

    # styling
    style = ttk.Style()
    bg = style.lookup("Body.TEntry", "fieldbackground")
    fg = style.lookup("Body.TEntry", "foreground")

    

    # ---------------- helper functions ---------------

    def cards_using(card_type):
        card_data = Data.get_file_data("card_data")
        for card in card_data.keys(): # Iterate through all cards
            if card_data[card["Card_Type"]] == card_type: # if card has card_type
                return card # return that cards ID

    def selected_type():
        sel = types_tree.selection() # get what value in the treeview is selected
        if not sel: # if it isnt selected
            return None # end
        return types_tree.item(sel[0], "values")[0] # else return selected value

    def refresh_types():
        types_tree.delete(*types_tree.get_children()) # remove all current data being displayed
        for name in Data.get_file_data("card_types"): # iterate through cardtypes in file
            types_tree.insert("", "end", values=(name,)) # insert item

    def clear_panel():
        for child in panel.winfo_children(): # for every widget in panel
            child.destroy() # remove

    # ---------------- left side ----------------
    left = ttk.Frame(window, style="Frame.TFrame")
    left.pack(side="left", anchor="n", padx=5, pady=5)

    # tree (table of values showing existing card_types)
    types_tree = ttk.Treeview(left, 
                              selectmode="browse", 
                              style="Body.Treeview",
                              columns=("name",), 
                              show="headings")
    
    types_tree.column("name", width=150)
    types_tree.heading("name", text="Card type")
    types_tree.pack()

    # add functions

    def flash(btn, text, original):
        btn.config(text=text) # set text of widget (button)
        window.after(800, lambda: btn.config(text=original)) # reset after 800 ms

    def add_type():
        new_type_string = new_type_entry.get().strip() # get entry data and remove invalid chars
        if new_type_string == "": # if the string is now empty
            flash(add_type_btn, "Empty", "Add") # tell the user the box is empty
            return # break
        if new_type_string in Data.get_file_data("card_types"): # if the entered card_type exists
            flash(add_type_btn, "Exists", "Add") # tell the user the card exists
            return # break
        Data.save_to_file("card_types", {new_type_string: {}}) # if good input write new card type to file with empty contents
        new_type_entry.delete(0, "end") # clear value user entered into entry
        refresh_types() # reload card_types table for new value

    
    # add entry and button
    add_row = ttk.Frame(left, style="Frame.TFrame") # frame to hold add buttons
    new_type_entry = ttk.Entry(add_row, style="Body.TEntry", width=14) # input for new name

    # button to confirm add
    add_type_btn = ttk.Button(add_row, text="Add", style="Body.TButton",command= lambda: add_type())
    add_row.pack(pady=(8, 2), fill="x")
    new_type_entry.pack(side="left", padx=2)
    add_type_btn.pack(side="left", padx=2)

    # rename / remove functions
    def rename_type():
        old = selected_type() # get selected card_type
        built_in_types = ["Basic", "Basic-&-Reversed","Entry","One-Sided"] # list of base card_types
        if old in built_in_types: # if selected card_type is in base card_types
            messagebox.showerror("Cannot remove", "built in type", parent=window) # give an error
            return # break
        if old is None: # if selected value doesnt exist
            return # break
        # raise dialog window asking for new name
        new = simpledialog.askstring("Rename card type", "New name:", 
                                     initialvalue=old, parent=window)
        if new is None: # if field is empty
            return     # cancel
        new = new.strip() 
        if new == "" or new == old: # if new is empty once stripped or same as the old one
            return # cancel
        if new in Data.get_file_data("card_types"): # if the name already exists
            messagebox.showerror("Rename", (new+"already exists."), parent=window)
            return

        card_types = Data.get_file_data("card_types") # get card_type data
        renamed = {} # empty dict for new card type data
        for key, value in card_types.items(): # iterate through card types
            if key == old: # if card type is the one being renamed
                renamed[new] = value # rename key
            else:
                renamed[key] = value # key is the same

        Data.save_whole_dict("card_types", renamed) # write the dict to file

        users = cards_using(old) # get ids of cards using card type

        if users: # if there are cards using the card type
            all_cards = Data.get_file_data("card_data") 

            updated_cards = {}
            for card_id, card in all_cards.items(): # iterate through all cards
                if card_id in users: # if card uses card type
                    new_card = dict(card)         
                    new_card["Card_Type"] = new
                    updated_cards[card_id] = new_card
                else:
                    updated_cards[card_id] = card

            Data.save_whole_dict("card_data", updated_cards)

        clear_panel() # delete all card types being shown
        refresh_types() # redraw from file

    def remove_type():
        built_in_types = ["Basic", "Basic-&-Reversed","Entry","One-Sided"]
        name = selected_type() # get what card type the user selected
        if name in built_in_types: # check if user is trying to remove built-in type
            messagebox.showerror("Cannot remove", "built in type", parent=window)
            return # end
        if name is None: # if empty
            return # end
        in_use = cards_using(name) # show cards using card_type
        if in_use: # if cards are using card type
            messagebox.showerror(
                "Can't remove",
                f'{len(in_use)} card(s) use "{name}". Delete or change them first.',
                parent=window)
            return # end
        
        if not in_use: # if no cards are using card type
            messagebox.askokcancel("Remove card type", 
                                      f'Remove "{name}" and its fields?',
                                      icon="warning", parent=window)
            return
        Data.delete_in_file("card_types", name)  # remove the key and the data it holds
        clear_panel()
        refresh_types()

    btn_row = ttk.Frame(left, style="Frame.TFrame")
    btn_row.pack(pady=5)

    # rename / remove buttons

    ttk.Button(btn_row, text="Rename", style="Body.TButton",
               command=rename_type).pack(side="left", padx=2)
    
    ttk.Button(btn_row, text="Remove", style="Body.TButton",
               command=remove_type).pack(side="left", padx=2)
    

    # ---------------- right: fields panel ----------------
    panel = ttk.Frame(window, style="Frame.TFrame")
    panel.pack(side="left", fill="both", expand=True, padx=5, pady=5)


    def show_fields():
        # create a panel for fields in card type
        clear_panel() # clear table
        card_type_fields = Data.get_file_data("card_types")[card_type_selected] # get fields of selected card type
        ttk.Label(panel, text="Fields of " + card_type_selected, style="Heading.TLabel").pack() # title 
        fields_tree = ttk.Treeview(panel, selectmode="browse", style="Body.Treeview", # table
                                   columns=("field", "type"), show="headings", height=8)
        fields_tree.heading("field", text="field") # heading 1 is field name
        fields_tree.heading("type", text="type") # heading 2 is type (text/media)
        fields_tree.column("field", width=90) # set heading 1 to have a width of 90
        fields_tree.column("type", width=90) # set heading 2 to have a width of 90
        fields_tree.pack(side="left", anchor="n", padx=5) # place the table

        boxes = ttk.Frame(panel, style="Frame.TFrame") # frame to hold entry boxes

        frnt_lbl = ttk.Label(boxes, text="Front of Card", style="Body.TLabel") # label for front entry

        # entry for fields which should be on the front of the card
        front_entry = Text(boxes, height=4, width=20, background=bg, foreground=fg,
                           insertbackground=fg, font=("Segoe UI", 12))
        bck_lbl = ttk.Label(boxes, text="Back of Card", style="Body.TLabel") # label for back entry

        # entry for fields which should be on the back of the card
        back_entry = Text(boxes, height=4, width=20, background=bg, foreground=fg,
                          insertbackground=fg, font=("Segoe UI", 12))

        # button to save fields 
        save_button = ttk.Button(boxes, text="Save", style="Body.TButton",
                                 command=lambda: save_field_configuration(save_button))
        # place elements
        boxes.pack(side="left", anchor="n")
        frnt_lbl.pack(anchor="w")
        front_entry.pack()
        bck_lbl.pack(anchor="w")
        back_entry.pack()
        save_button.pack()

        front_fields = []
        back_fields = []

        # insert data into table showing fields of a card_type
        for field, (side, field_type) in card_type_fields.items(): # iterate through fields in card type
            fields_tree.insert("", "end", values=(field, field_type)) # insert field_name and its type
            if side in ("Front", "Both"): # if the field should be on the front
                front_fields.append(field) # add to front values
            if side in ("Back", "Both"): # if the field should be on the back
                back_fields.append(field) # add to back values
        front_entry.insert("1.0", "\n".join(front_fields)) # add a new line char
        back_entry.insert("1.0", "\n".join(back_fields)) # add a new line char

        field_row = ttk.Frame(boxes, style="Frame.TFrame") # create a frame for field entry boxes
        field_row.pack(pady=10, anchor="w") # place it
        new_name = ttk.Entry(field_row, style="Body.TEntry", width=12) # entry for name
        new_type = ttk.Combobox(field_row, style="Body.TCombobox", width=8, # entry for type (values are Text/Image)
                                values=["Text", "Image"], state="readonly")


        # add new field button
        add_btn = ttk.Button(field_row, text="Add field", style="Body.TButton", command= lambda: add_field())
        # place widgets
        new_name.pack(side="left", padx=2)
        new_type.pack(side="left", padx=2)
        add_btn.pack(side="left", padx=2)

        def add_field():
            # adds a new field to the card type defaultly places it on the front of the card
            name = new_name.get().strip() # get entry data and remove whitespace
            media_type = new_type.get().strip() # get entry data and remove whitespace
            if not name or not media_type: # if either is now empty
                flash(add_btn, "Empty fields", "Add field") # tell user
                return # end
            existing = Data.get_file_data("card_types")[card_type_selected] # get card type data
            if name in existing: # if field name already exists (cannot repeat keys)
                flash(add_btn, "Name exists", "Add field") # tell user
                return # end
            # else append existing file with new field (add it to the front at first)
            Data.save_to_file("card_types",
                              {card_type_selected: {**existing, name: ["Front", media_type]}})
            
            fields_tree.insert("", "end", values=(name, media_type)) # insert the new field into the table
            # insert the new field into the front entry box at the end 
            front_entry.insert("end", ("\n" if front_entry.get("1.0", "end-1c") else "") + name)
            new_name.delete(0, "end") # remove data from new name entry
            flash(add_btn, "Added", "Add field") # tell user 


        def save_field_configuration(btn):

            # list of fields in front, and back 
            fnt_entry_data = front_entry.get("1.0",END).split("\n")
            bck_entry_data = back_entry.get("1.0",END).split("\n")
            current_card_layout = Data.get_file_data("card_types")[card_type_selected]
            new_field_layout = {}
            # list of fields which are pressent in both
            both_fields = list(set(fnt_entry_data).intersection(bck_entry_data))

            built_in_types = ["Basic", "Basic-&-Reversed","Entry","One-Sided"]
            if card_type_selected in built_in_types: # if card is in existing types
                messagebox.showerror("Cannot Append", "built in type", parent=window) # cant change
                return # end


    
            # front
            for field in fnt_entry_data: # loop through fields in the front of the card
                if field in current_card_layout: # if field exists in the card_type_selected
                    if field not in both_fields: # if field is not on both sides
                        new_data = {field: ["Front", current_card_layout[field][1]]} # update fields position to front
                        new_field_layout.update(new_data)
            # back
            for field in bck_entry_data: # loop through fields on the back of the card
                if field in current_card_layout: # if field exists in the card_type_selected
                    if field not in both_fields: # if field is not on both sides
                        new_data = {field: ["Back", current_card_layout[field][1]]} # update fields position ot back
                        new_field_layout.update(new_data) 

            # both
            for field in both_fields: # iterate through fields on both sides
                if field in current_card_layout: # if field in card type
                    new_data = {field: ["Both", current_card_layout[field][1]]} # set it to exist on both sides
                    new_field_layout.update(new_data) 

            # replace card type in file with new_card_type_field_layout
            Data.delete_in_file("card_types", card_type_selected)
            # write cashe into file
            Data.save_to_file("card_types", {card_type_selected: new_field_layout})

        return front_entry, back_entry


    def on_type_select(event):
        global front_entry, back_entry, card_type_selected
        card_type_selected = selected_type()
        if card_type_selected is not None:
            front_field, back_field = show_fields()


    types_tree.bind("<<TreeviewSelect>>", on_type_select)
    refresh_types()


