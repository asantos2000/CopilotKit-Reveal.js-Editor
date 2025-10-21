import reflex as rx
from app.state import PresentationState
from app.components.sidebar import sidebar
from app.components.main_panel import main_panel
from app.components.copilot_panel import copilot_panel
from app.components.presentation_view import presentation_view
from app.components.shortcuts_modal import shortcuts_modal


def index() -> rx.Component:
    return rx.el.div(
        rx.cond(
            PresentationState.presentation_mode,
            presentation_view(),
            rx.el.div(
                sidebar(),
                main_panel(),
                copilot_panel(),
                class_name="flex h-screen bg-slate-950 font-['Inter']",
            ),
        ),
        shortcuts_modal(),
        rx.window_event_listener(
            on_key_down=lambda e: PresentationState.handle_key_press(e)
        ),
        class_name="h-screen w-screen",
    )


app = rx.App(
    theme=rx.theme(appearance="light"),
    head_components=[
        rx.el.link(rel="preconnect", href="https://fonts.googleapis.com"),
        rx.el.link(rel="preconnect", href="https://fonts.gstatic.com", cross_origin=""),
        rx.el.link(
            href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap",
            rel="stylesheet",
        ),
        rx.el.script(src="https://unpkg.com/reveal.js/dist/reveal.js"),
        rx.el.link(
            rel="stylesheet", href="https://unpkg.com/reveal.js/dist/reveal.css"
        ),
        rx.el.link(
            rel="stylesheet", href="https://unpkg.com/reveal.js/dist/theme/black.css"
        ),
    ],
)
app.add_page(index)