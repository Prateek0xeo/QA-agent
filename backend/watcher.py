import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import threading
import os

class DocumentHandler(FileSystemEventHandler):
    def __init__(self, callback):
        self.callback = callback

    def on_modified(self, event):
        if not event.is_directory:
            print(f"File modified: {event.src_path}")
            self.callback(event.src_path)

    def on_created(self, event):
        if not event.is_directory:
            print(f"File created: {event.src_path}")
            self.callback(event.src_path)

class FolderWatcher:
    def __init__(self, folder_path, callback):
        self.folder_path = folder_path
        self.callback = callback
        self.observer = Observer()

    def start(self):
        if not os.path.exists(self.folder_path):
            os.makedirs(self.folder_path)
        
        event_handler = DocumentHandler(self.callback)
        self.observer.schedule(event_handler, self.folder_path, recursive=False)
        self.observer.start()
        print(f"Started watching {self.folder_path}")

    def stop(self):
        self.observer.stop()
        self.observer.join()

# Example usage
# def on_change(file_path):
#     print(f"Processing {file_path}")
# watcher = FolderWatcher("./data", on_change)
# watcher.start()
