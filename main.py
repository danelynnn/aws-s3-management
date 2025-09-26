from tkinter import Tk
from tkinter.ttk import Frame, Entry, Treeview, Progressbar, Button

import subprocess

import threading

import os

import json_stream

bucket_name = "archiveofmyown"
current_page = 0
loaded_file = None

app = Tk()  # main app window
app.title("files")

frame = Frame(app, width=1500, padding=8)  # main frame within the app window
frame.grid(columnspan=2, rowspan=3)

bucket_name_input = Entry(frame)
bucket_name_input.grid(column=0)
bucket_name_input.insert(0, bucket_name)

columns = {"size": "Size", "modified": "Modified"}
lst = Treeview(frame, columns=list(columns.keys()))
app.update()
lst.column("#0", width=700)
lst.grid(columnspan=1, rowspan=1)
lst["columns"] = list(columns.keys())
for key, value in columns.items():
    lst.heading(key, text=value)


def refresh_command():
    thread = threading.Thread(target=load_data, kwargs={"refresh": True})
    thread.start()


refresh_button = Button(frame, text="refresh", command=refresh_command)
refresh_button.grid(column=1, row=1)


def next_page():
    thread = threading.Thread(target=load_data)
    thread.start()


next_button = Button(frame, text=">", command=next_page)
next_button.grid(column=0, row=2)

progress = Progressbar(frame)
progress.grid(columnspan=2)


cursor = 0


def load_data(amount=50, refresh=False):
    global loaded_file
    global cursor

    # if our file isn't loaded into memory, load it
    if not loaded_file or refresh:
        # if we don't have a file, pull it
        if not os.path.exists("file.json") or refresh:
            progress.step(50)

            with open("file.json", "w") as file:
                completed = subprocess.run(
                    [
                        "aws",
                        "s3api",
                        "list-objects",
                        "--bucket",
                        bucket_name_input.get(),
                        "--query",
                        "sort_by(Contents, &Key)",
                    ],
                    stdout=file,
                    shell=True,
                )

            progress.step(50)

        global jsonfile
        jsonfile = open("file.json", "r")
        loaded_file = json_stream.load(jsonfile, persistent=True)

    lst.delete(*lst.get_children())
    for _ in range(amount):
        row = loaded_file[cursor]
        lst.insert(
            "",
            "end",
            cursor,
            text=row["Key"],
            values=[row["Size"], row["LastModified"]],
        )
        cursor += 1


app.mainloop()
