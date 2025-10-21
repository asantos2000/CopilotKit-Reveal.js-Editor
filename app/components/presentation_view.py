import reflex as rx
from app.state import PresentationState
from app.components.main_panel import (
    render_title_slide,
    render_content_slide,
    render_two_column_slide,
    render_image_text_slide,
)


def presentation_slide(slide: rx.Var[dict]) -> rx.Component:
    return rx.el.section(
        rx.el.div(
            rx.match(
                slide["layout"],
                ("title", render_title_slide(slide)),
                ("content", render_content_slide(slide)),
                ("two_column", render_two_column_slide(slide)),
                ("image_text", render_image_text_slide(slide)),
                render_content_slide(slide),
            ),
            class_name="w-full h-full flex items-center justify-center p-16",
        ),
        class_name=rx.cond(
            slide["theme"] == "dark",
            "bg-slate-800 text-white h-full",
            "bg-white text-slate-800 h-full",
        ),
    )


def presentation_view() -> rx.Component:
    return rx.el.div(
        rx.el.button(
            rx.icon("x"),
            on_click=PresentationState.exit_presentation,
            class_name="absolute top-6 right-6 z-50 text-white bg-black/50 p-2 rounded-full hover:bg-black/80 transition-all scale-100 hover:scale-110",
        ),
        rx.el.div(
            rx.el.div(
                rx.foreach(PresentationState.slides, presentation_slide),
                class_name="slides",
            ),
            class_name="reveal h-full w-full",
        ),
        class_name="w-screen h-screen bg-black",
    )