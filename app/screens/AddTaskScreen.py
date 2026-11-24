from datetime import date
from textual.app import ComposeResult
from textual.screen import Screen
from textual.widgets import Header, Footer, Label, Button, Input, Select, MaskedInput, TextArea, Markdown, Static
from textual.containers import Vertical, Horizontal

from ..models import Task, TaskKind
from ..services import add_task


class AddTaskScreen(Screen):
    DEFAULT_CSS = """
    AddTaskScreen {
        align: center middle;
    }
    #form {
        align: center middle;
        margin: 1 0;
        width: 70;
        padding: 1 2;
        border: round $panel;
    }
    #form Label {
        text-style: bold;
        text-align: center;
        padding-bottom: 1;
    }
    #title, #deadline, #kind {
        width: 1fr;
        margin-bottom: 1;
    }
    #md {
        height: 1fr;
        width: 1fr;
        border: round $panel;
        margin-top: 1;
    }
    #buttons {
        align: center middle;
        margin-top: 1;
    }
    #cancel, #save {
        margin-bottom: 1;
    }
    """
    
    BINDINGS = [
        ("c", "cycle_viewmode", "Change markdown field mode"),
    ]
    MODES = ["edit", "view"]

    def __init__(self, parent_id: str | None = None, parent_title: str | None = None) -> None:
        super().__init__()
        self.parent_id = parent_id
        self.parent_title = parent_title
        self.viewmode = "edit"

    def compose(self) -> ComposeResult:
        yield Header()
        with Vertical(id="form"):
            if self.parent_id:
                yield Label(f"New Subtask of {self.parent_title}")
            else:
                yield Label("New Task")
                yield Select([("Subtask", TaskKind.SUBTASK), ("Task", TaskKind.TASK)], allow_blank=False, id="kind")
            yield Input(placeholder="Title", id="title", max_length=50)
            yield MaskedInput(template="9999-99-99", id="deadline")
            with Horizontal(id="md"):
                yield TextArea(language="markdown", id="desc", classes="text-field")
                yield Markdown(classes="text-field", id="view")
            with Vertical(id="buttons"):
                yield Button("Save", id="save")
                yield Button("Cancel", id="cancel")
        yield Footer()

    def apply_viewmode(self) -> None:
        ta = self.query_one("#desc", TextArea)
        md = self.query_one("#view", Markdown)
        if self.viewmode == "edit":
            ta.display = True
            md.display = False
        else:
            ta.display = False
            md.display = True

    def on_mount(self) -> None:
        self.apply_viewmode()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "save":
            title = self.query_one("#title", Input).value
            if not title:
                self.notify("Enter the title", severity="warning")
                return None
            
            if self.parent_id:
                kind = TaskKind.SUBTASK
                parent_id = self.parent_id
            else:
                kind = self.query_one("#kind", Select).value
                parent_id = None

            deadline = self.query_one("#deadline", MaskedInput).value
            try:
                deadline = date.fromisoformat(deadline) if deadline else None
            except ValueError:
                self.notify("Invalid date format", severity="error")
                return None

            desc_md = self.query_one("#desc", TextArea).text

            new_task = Task(title=title, parent = parent_id, kind=kind, deadline=deadline, desc_md=desc_md)
            self.app.tasks = add_task(new_task, self.app.tasks)
            self.notify(f"Task - {title} - created")
            self.app.pop_screen()

        elif event.button.id == "cancel":
            self.app.pop_screen()

    def on_select_changed(self, event: Select.Changed) -> None:
        if event.select.id == "kind":
            select_wid = self.query_one("#kind", Select)
            maskedin_wid = self.query_one("#deadline", MaskedInput)
            maskedin_wid.disabled = True if select_wid.value == TaskKind.TASK else False
            maskedin_wid.clear()

    def on_text_area_changed(self, event: TextArea.Changed) -> None:
        self.query_one(Markdown).update(event.text_area.text)
    
    def action_cycle_viewmode(self) -> None:
        i = (self.MODES.index(self.viewmode) + 1) % len(self.MODES)
        self.viewmode = self.MODES[i]
        self.apply_viewmode()
