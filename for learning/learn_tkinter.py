from tkinter import *

root = Tk()

"""
# creating a label 
mylabel1 = Label(root, text="Hello world").grid(row=0, column=0)
mylabel2 = Label(root, text="My name is Nouh").grid(row=1, column=0)

#mylabel1.grid(row=0, column=0)
#mylabel2.grid(row=1, column=0)
"""
def myclick():
    mylabel = Label(root, text="The roooooooooooooook")
    mylabel.pack()
    
mybutton = Button(root, text="Click", padx=40, pady=7, command=myclick, fg="black", bg="green")
mybutton.pack()



root.mainloop()

