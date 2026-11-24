import json
from textual.app import App
from textual.reactive import reactive
from .services import load, save
from .models import Task

from .screens.TodayScreen import TodayScreen

class Tsks(App):
    tasks = reactive([], init=False)
    
    def on_mount(self) -> None:
        try:
            self.tasks = load()
        except (json.JSONDecodeError, OSError, ValueError) as error:
            self.notify(f"Could not decode tasks: {error}", severity="error")
            self.tasks = []
        finally:
            self.push_screen(TodayScreen())

    def watch_tasks(self, new_tasks):
        try:
            save(new_tasks)
        except OSError as error:
            self.notify(f"Could not save tasks: {error}", severity="error")

if __name__ == "__main__":
    app = Tsks()
    app.run()
