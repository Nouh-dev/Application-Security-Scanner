from tkinter import *

root = Tk()

e = Entry(root, width=50)
e.pack()
e.insert(0, "Enter your name...")


def myclick():
    mylabel = Label(root, text=f"Hello {e.get()}")
    mylabel.pack()
    
mybutton = Button(root, text="Enter your name", padx=40, pady=7, command=myclick, fg="black", bg="white")
mybutton.pack()



root.mainloop()