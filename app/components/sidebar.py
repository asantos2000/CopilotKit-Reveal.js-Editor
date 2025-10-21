import reflex as rx
from app.state import PresentationState


def slide_thumbnail(slide: rx.Var[dict], index: rx.Var[int]) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.p(
                index + 1,
                class_name="absolute top-2 left-2 text-xs font-bold text-slate-500",
            ),
            rx.el.p(slide["title"], class_name="text-sm font-medium text-slate-300"),
            rx.el.div(
                rx.el.button(
                    rx.icon("copy", class_name="size-4"),
                    on_click=lambda: PresentationState.duplicate_slide(index),
                    class_name="p-1 text-slate-400 hover:text-white hover:bg-slate-600 rounded transition-colors",
                    title="Duplicate Slide",
                ),
                rx.el.button(
                    rx.icon("trash-2", class_name="size-4"),
                    on_click=lambda: PresentationState.remove_slide(index),
                    class_name="p-1 text-red-500/70 hover:text-red-500 hover:bg-red-950/50 rounded transition-colors",
                    title="Delete Slide",
                ),
                class_name="absolute top-2 right-2 flex gap-1 opacity-0 group-hover:opacity-100 transition-opacity",
            ),
            class_name="w-full h-24 flex items-center justify-center p-4 text-center",
        ),
        on_click=lambda: PresentationState.set_current_slide(index),
        class_name=rx.cond(
            PresentationState.current_slide == index,
            "relative group bg-slate-700 border-2 border-blue-500 rounded-lg cursor-pointer transition-all duration-200",
            "relative group bg-slate-800 border-2 border-slate-800 rounded-lg cursor-pointer hover:border-slate-700 transition-all duration-200",
        ),
    )


def sidebar() -> rx.Component:
    return rx.el.aside(
        rx.el.div(
            rx.foreach(PresentationState.slides, slide_thumbnail),
            class_name="flex-1 flex flex-col gap-4 p-4 overflow-y-auto",
        ),
        rx.el.div(
            rx.el.button(
                rx.icon("plus", class_name="mr-2"),
                "Add Slide",
                on_click=PresentationState.add_slide,
                class_name="w-full flex items-center justify-center bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-colors",
            ),
            class_name="p-4 border-t border-slate-800",
        ),
        rx.el.div(
            rx.el.p(
                f"Slide {PresentationState.current_slide + 1} of {PresentationState.total_slides}",
                class_name="text-xs text-slate-500 font-medium",
            ),
            class_name="p-2 text-center border-t border-slate-800",
        ),
        class_name="w-64 bg-slate-900 text-white flex flex-col h-screen border-r border-slate-800",
    )