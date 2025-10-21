import reflex as rx
from app.state import PresentationState, ChatMessage


def editor_panel() -> rx.Component:
    return rx.el.div(
        rx.el.h3("Title", class_name="text-sm font-semibold text-slate-300 mb-2"),
        rx.el.input(
            on_change=PresentationState.update_slide_title,
            class_name="w-full bg-slate-800 rounded-md px-3 py-2 text-slate-100 mb-4 border border-slate-700 focus:border-blue-500 focus:ring-blue-500 transition-all",
            default_value=PresentationState.current_slide_data["title"],
        ),
        rx.el.h3("Content", class_name="text-sm font-semibold text-slate-300 mb-2"),
        rx.el.textarea(
            on_change=PresentationState.update_slide_content,
            class_name="w-full h-32 bg-slate-800 rounded-md px-3 py-2 text-slate-100 mb-4 border border-slate-700 focus:border-blue-500 focus:ring-blue-500 transition-all",
            default_value=PresentationState.current_slide_data["content"],
        ),
        rx.el.h3(
            "Speaker Notes", class_name="text-sm font-semibold text-slate-300 mb-2"
        ),
        rx.el.textarea(
            on_change=PresentationState.update_slide_notes,
            class_name="w-full h-24 bg-slate-800 rounded-md px-3 py-2 text-slate-100 mb-4 border border-slate-700 focus:border-blue-500 focus:ring-blue-500 transition-all",
            default_value=PresentationState.current_slide_data["notes"],
            placeholder="Add speaker notes here...",
        ),
        rx.el.h3("Layout", class_name="text-sm font-semibold text-slate-300 mb-2"),
        rx.el.select(
            ["title", "content", "two_column", "image_text"],
            value=PresentationState.current_slide_data["layout"],
            on_change=PresentationState.update_slide_layout,
            class_name="w-full bg-slate-800 rounded-md px-3 py-2 text-slate-100 mb-4 border border-slate-700 focus:border-blue-500 focus:ring-blue-500 transition-all",
        ),
        rx.el.h3("Theme", class_name="text-sm font-semibold text-slate-300 mb-2"),
        rx.el.select(
            ["light", "dark"],
            value=PresentationState.current_slide_data["theme"],
            on_change=PresentationState.update_slide_theme,
            class_name="w-full bg-slate-800 rounded-md px-3 py-2 text-slate-100 mb-4 border border-slate-700 focus:border-blue-500 focus:ring-blue-500 transition-all",
        ),
        rx.el.h3("Image", class_name="text-sm font-semibold text-slate-300 mb-2"),
        rx.upload.root(
            rx.el.div(
                rx.icon("cloud_upload", class_name="mx-auto h-8 w-8 text-slate-500"),
                rx.el.p("Drag & drop an image or click to select", class_name="mt-2"),
                class_name="border-2 border-dashed border-slate-700 rounded-lg p-6 text-center text-slate-400 text-sm hover:border-slate-600 transition-colors",
            ),
            id="image_upload",
            multiple=False,
            accept={"image/*": []},
        ),
        rx.foreach(
            rx.selected_files("image_upload"),
            lambda file: rx.el.div(file, class_name="text-slate-400 text-sm mt-2"),
        ),
        rx.el.button(
            "Upload Image",
            on_click=PresentationState.handle_upload(rx.upload_files("image_upload")),
            class_name="w-full mt-4 bg-blue-600 text-white py-2 rounded-lg hover:bg-blue-700 transition-colors",
        ),
        class_name="p-4 space-y-4",
    )


def chat_message(message: ChatMessage) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.markdown(message["content"], class_name="prose prose-sm prose-invert"),
            class_name=rx.cond(
                message["role"] == "user",
                "bg-blue-950/50 p-3 rounded-lg border border-blue-800/50 text-slate-200",
                "bg-slate-800 p-3 rounded-lg text-slate-300",
            ),
        ),
        class_name=rx.cond(message["role"] == "user", "flex justify-end", "flex"),
    )


def ai_assistant_panel() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.foreach(PresentationState.ai_chat_messages, chat_message),
            class_name="flex-1 p-4 space-y-4 overflow-y-auto",
        ),
        rx.cond(
            PresentationState.ai_loading,
            rx.el.div(rx.spinner(size="3"), class_name="px-4 py-2 text-slate-400"),
            rx.fragment(),
        ),
        rx.el.div(
            rx.el.div(
                rx.el.button(
                    "Generate Slide",
                    on_click=PresentationState.generate_slide_content,
                    class_name="bg-slate-700 text-xs px-2 py-1 rounded-md hover:bg-slate-600 transition-colors",
                ),
                rx.el.button(
                    "Improve Content",
                    on_click=PresentationState.improve_slide_content,
                    class_name="bg-slate-700 text-xs px-2 py-1 rounded-md hover:bg-slate-600 transition-colors",
                ),
                rx.el.button(
                    "Generate All",
                    on_click=PresentationState.generate_presentation,
                    class_name="bg-slate-700 text-xs px-2 py-1 rounded-md hover:bg-slate-600 transition-colors",
                ),
                class_name="flex gap-2 mb-2",
            ),
            rx.el.form(
                rx.el.input(
                    name="ai_input",
                    placeholder="Ask AI to generate or edit...",
                    class_name="w-full bg-slate-800 rounded-md px-3 py-2 text-slate-100 border border-slate-700 focus:border-blue-500 focus:ring-blue-500 transition-all",
                ),
                on_submit=PresentationState.send_ai_message,
                reset_on_submit=True,
                width="100%",
            ),
            class_name="p-4 border-t border-slate-800",
        ),
        class_name="h-full flex flex-col",
    )


class CopilotPanelState(rx.State):
    active_tab: str = "editor"

    @rx.event
    def set_tab(self, tab: str):
        self.active_tab = tab


def copilot_panel() -> rx.Component:
    return rx.el.aside(
        rx.el.div(
            rx.el.div(
                rx.el.button(
                    "Editor",
                    on_click=lambda: CopilotPanelState.set_tab("editor"),
                    class_name=rx.cond(
                        CopilotPanelState.active_tab == "editor",
                        "px-4 py-2 text-slate-100 font-semibold border-b-2 border-blue-500 transition-colors",
                        "px-4 py-2 text-slate-400 font-medium hover:text-slate-200 transition-colors",
                    ),
                ),
                rx.el.button(
                    "AI Assistant",
                    on_click=lambda: CopilotPanelState.set_tab("ai"),
                    class_name=rx.cond(
                        CopilotPanelState.active_tab == "ai",
                        "px-4 py-2 text-slate-100 font-semibold border-b-2 border-blue-500 transition-colors",
                        "px-4 py-2 text-slate-400 font-medium hover:text-slate-200 transition-colors",
                    ),
                ),
                class_name="flex border-b border-slate-800",
            ),
            rx.cond(
                CopilotPanelState.active_tab == "editor",
                editor_panel(),
                ai_assistant_panel(),
            ),
            class_name="h-full flex flex-col",
        ),
        class_name="w-96 bg-slate-900 border-l border-slate-800",
    )