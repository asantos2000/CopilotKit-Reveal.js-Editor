import reflex as rx
from app.state import PresentationState


def shortcut_item(key: str, description: str) -> rx.Component:
    return rx.el.div(
        rx.el.kbd(
            key,
            class_name="px-2 py-1.5 text-xs font-semibold text-gray-800 bg-gray-100 border border-gray-200 rounded-lg",
        ),
        rx.el.span(description, class_name="text-sm text-gray-300"),
        class_name="flex items-center justify-between",
    )


def shortcuts_modal() -> rx.Component:
    return rx.radix.primitives.dialog.root(
        rx.radix.primitives.dialog.trigger(
            rx.el.button(
                rx.icon("keyboard", class_name="size-5"),
                on_click=PresentationState.toggle_shortcuts_modal,
                class_name="absolute bottom-4 left-4 z-50 text-slate-400 bg-slate-800/80 p-2 rounded-full hover:bg-slate-700 hover:text-slate-100 transition-all",
            )
        ),
        rx.radix.primitives.dialog.content(
            rx.radix.primitives.dialog.title(
                "Keyboard Shortcuts", class_name="text-lg font-bold text-slate-100"
            ),
            rx.el.div(
                shortcut_item("→", "Next Slide"),
                shortcut_item("←", "Previous Slide"),
                shortcut_item("Cmd/Ctrl + D", "Duplicate Slide"),
                shortcut_item("Delete", "Delete Slide"),
                shortcut_item("?", "Show this help"),
                class_name="flex flex-col gap-4 mt-4",
            ),
            rx.el.div(
                rx.el.button(
                    "Close",
                    on_click=PresentationState.toggle_shortcuts_modal,
                    class_name="mt-6 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-colors",
                ),
                class_name="flex justify-end",
            ),
            class_name="bg-slate-800 border border-slate-700 rounded-lg p-6 text-white",
        ),
        open=PresentationState.show_shortcuts_modal,
    )