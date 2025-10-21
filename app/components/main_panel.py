import reflex as rx
from app.state import PresentationState


def render_title_slide(slide: rx.Var[dict]) -> rx.Component:
    return rx.el.div(
        rx.el.h1(slide["title"], class_name="text-5xl font-bold text-slate-800 mb-4"),
        rx.el.p(slide["content"], class_name="text-xl text-slate-600"),
        class_name="text-center",
    )


def render_content_slide(slide: rx.Var[dict]) -> rx.Component:
    return rx.el.div(
        rx.el.h2(slide["title"], class_name="text-3xl font-bold text-slate-800 mb-4"),
        rx.el.p(slide["content"], class_name="text-lg text-slate-700"),
        class_name="w-full text-left",
    )


def render_two_column_slide(slide: rx.Var[dict]) -> rx.Component:
    content_parts = slide["content"].split("""
---
""")
    return rx.el.div(
        rx.el.h2(
            slide["title"],
            class_name="text-3xl font-bold text-slate-800 mb-6 absolute top-12",
        ),
        rx.el.div(
            rx.el.div(content_parts[0], class_name="text-slate-700"),
            rx.el.div(
                rx.cond(content_parts.length() > 1, content_parts[1], ""),
                class_name="text-slate-700",
            ),
            class_name="grid grid-cols-2 gap-8 w-full mt-12",
        ),
        class_name="w-full text-left flex flex-col items-center",
    )


def render_image_text_slide(slide: rx.Var[dict]) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h2(
                slide["title"], class_name="text-3xl font-bold text-slate-800 mb-4"
            ),
            rx.el.p(slide["content"], class_name="text-lg text-slate-700 mt-4"),
            class_name="w-1/2 pr-8",
        ),
        rx.el.div(
            rx.cond(
                slide["image"],
                rx.image(
                    src=rx.get_upload_url(slide["image"]),
                    class_name="w-full h-full object-cover rounded-lg",
                ),
                rx.el.div(
                    rx.icon("image", class_name="text-slate-400"),
                    class_name="w-full h-full bg-slate-100 rounded-lg flex items-center justify-center",
                ),
            ),
            class_name="w-1/2 h-full",
        ),
        class_name="w-full flex items-center",
    )


def slide_view() -> rx.Component:
    return rx.el.div(
        rx.match(
            PresentationState.current_slide_data["layout"],
            ("title", render_title_slide(PresentationState.current_slide_data)),
            ("content", render_content_slide(PresentationState.current_slide_data)),
            (
                "two_column",
                render_two_column_slide(PresentationState.current_slide_data),
            ),
            (
                "image_text",
                render_image_text_slide(PresentationState.current_slide_data),
            ),
            render_content_slide(PresentationState.current_slide_data),
        ),
        class_name=rx.cond(
            PresentationState.current_slide_data["theme"] == "dark",
            "bg-slate-800 text-white rounded-2xl shadow-lg w-full max-w-4xl h-[480px] p-12 flex items-center justify-center",
            "bg-white text-slate-800 rounded-2xl shadow-lg w-full max-w-4xl h-[480px] p-12 flex items-center justify-center",
        ),
    )


def main_panel() -> rx.Component:
    return rx.el.main(
        rx.el.div(
            rx.el.div(
                rx.el.p(
                    f"SLIDE {PresentationState.current_slide + 1} OF {PresentationState.total_slides}",
                    class_name="text-xs font-bold tracking-widest text-slate-500",
                ),
                rx.el.div(
                    rx.el.button(
                        rx.icon("chevron-left"),
                        on_click=PresentationState.prev_slide,
                        disabled=PresentationState.current_slide == 0,
                        class_name="p-2 rounded-md text-slate-400 hover:bg-slate-700 hover:text-slate-100 disabled:opacity-50 disabled:cursor-not-allowed transition-colors",
                    ),
                    rx.el.button(
                        rx.icon("chevron-right"),
                        on_click=PresentationState.next_slide,
                        disabled=PresentationState.current_slide
                        >= PresentationState.total_slides - 1,
                        class_name="p-2 rounded-md text-slate-400 hover:bg-slate-700 hover:text-slate-100 disabled:opacity-50 disabled:cursor-not-allowed transition-colors",
                    ),
                    class_name="flex items-center gap-2",
                ),
                class_name="flex items-center justify-between w-full max-w-4xl mb-8",
            ),
            slide_view(),
            rx.el.div(
                rx.el.button(
                    rx.icon("play", class_name="mr-2"),
                    "Present",
                    on_click=PresentationState.start_presentation,
                    class_name="mt-8 bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 transition-all flex items-center shadow-lg shadow-blue-600/20 hover:shadow-xl hover:shadow-blue-600/30",
                ),
                class_name="absolute bottom-8",
            ),
            class_name="flex flex-col items-center justify-center w-full h-full relative",
        ),
        class_name="flex-1 bg-slate-900 text-white p-8",
    )