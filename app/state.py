import reflex as rx
from typing import TypedDict, Literal
import os
import openai
import json
import logging

SlideLayout = Literal["title", "content", "two_column", "image_text"]
SlideTheme = Literal["light", "dark"]


class Slide(TypedDict):
    title: str
    content: str
    layout: SlideLayout
    theme: SlideTheme
    image: str | None
    notes: str


class ChatMessage(TypedDict):
    role: Literal["user", "assistant"]
    content: str


class PresentationState(rx.State):
    show_shortcuts_modal: bool = False
    slides: list[Slide] = [
        {
            "title": "Title slide",
            "content": """This is the first slide.
Welcome to our presentation!""",
            "layout": "title",
            "theme": "light",
            "image": None,
            "notes": "",
        }
    ]
    current_slide: int = 0
    uploaded_image: str = ""
    ai_chat_messages: list[ChatMessage] = []
    ai_input: str = ""
    ai_loading: bool = False
    presentation_mode: bool = False
    current_presentation_slide: int = 0

    @rx.event
    def add_slide(self):
        self.slides.append(
            {
                "title": f"Slide {len(self.slides) + 1}",
                "content": "New slide content",
                "layout": "content",
                "theme": "light",
                "image": None,
                "notes": "",
            }
        )

    @rx.event
    def remove_slide(self, index: int):
        if len(self.slides) > 1:
            self.slides.pop(index)
            if self.current_slide >= len(self.slides):
                self.current_slide = len(self.slides) - 1
            elif self.current_slide == index and index > 0:
                self.current_slide -= 1

    @rx.event
    def set_current_slide(self, index: int):
        self.current_slide = index

    @rx.event
    def next_slide(self):
        if self.current_slide < len(self.slides) - 1:
            self.current_slide += 1

    @rx.event
    def prev_slide(self):
        if self.current_slide > 0:
            self.current_slide -= 1

    @rx.event
    def reorder_slides(self, old_index: int, new_index: int):
        if 0 <= old_index < len(self.slides) and 0 <= new_index < len(self.slides):
            slide = self.slides.pop(old_index)
            self.slides.insert(new_index, slide)

    @rx.event
    def start_presentation(self):
        self.presentation_mode = True
        self.current_presentation_slide = self.current_slide
        return rx.call_script("""
            setTimeout(() => {
                const deck = new Reveal(document.querySelector('.reveal'), {
                    embedded: true,
                    hash: false,
                    history: false,
                    controls: true,
                    progress: true,
                    slideNumber: 'c/t',
                    keyboard: true,
                });
                deck.initialize();
                deck.slide(this.current_presentation_slide, 0, 0);
                deck.on('slidechanged', event => {
                    this.set_current_presentation_slide(event.indexh);
                });
            }, 100);
            """)

    @rx.event
    def exit_presentation(self):
        self.presentation_mode = False
        self.current_slide = self.current_presentation_slide
        return rx.call_script("if (window.Reveal) { Reveal.destroy(); }")

    @rx.event
    def set_current_presentation_slide(self, index: int):
        self.current_presentation_slide = index

    @rx.event
    def update_slide_content(self, content: str):
        self.slides[self.current_slide]["content"] = content

    @rx.event
    def update_slide_title(self, title: str):
        self.slides[self.current_slide]["title"] = title

    @rx.event
    def update_slide_layout(self, layout: SlideLayout):
        self.slides[self.current_slide]["layout"] = layout

    @rx.event
    def update_slide_theme(self, theme: SlideTheme):
        self.slides[self.current_slide]["theme"] = theme

    @rx.event
    def update_slide_notes(self, notes: str):
        self.slides[self.current_slide]["notes"] = notes

    @rx.event
    def duplicate_slide(self, index: int):
        if 0 <= index < len(self.slides):
            slide_copy = self.slides[index].copy()
            slide_copy["title"] = f"{slide_copy['title']} (Copy)"
            self.slides.insert(index + 1, slide_copy)

    @rx.event
    def toggle_shortcuts_modal(self):
        self.show_shortcuts_modal = not self.show_shortcuts_modal

    @rx.event
    def handle_key_press(self, event: dict | str):
        key = ""
        ctrl_key = False
        meta_key = False
        if isinstance(event, dict):
            key = event.get("key", "")
            ctrl_key = event.get("ctrlKey", False)
            meta_key = event.get("metaKey", False)
        elif isinstance(event, str):
            key = event
        if self.presentation_mode:
            return
        if key == "ArrowRight":
            return PresentationState.next_slide
        if key == "ArrowLeft":
            return PresentationState.prev_slide
        if key == "Delete" or key == "Backspace":
            return PresentationState.remove_slide(self.current_slide)
        if key == "d" and (ctrl_key or meta_key):
            yield rx.call_script("event.preventDefault()")
            yield PresentationState.duplicate_slide(self.current_slide)
        if key == "?":
            return PresentationState.toggle_shortcuts_modal

    @rx.event
    async def handle_upload(self, files: list[rx.UploadFile]):
        if not files:
            return rx.toast.error("No files selected")
        for file in files:
            upload_data = await file.read()
            outfile = rx.get_upload_dir() / file.name
            with outfile.open("wb") as f:
                f.write(upload_data)
            self.slides[self.current_slide]["image"] = file.name
        return rx.toast.success(f"Uploaded {file.name}")

    async def _call_openai(self, messages: list[dict], **kwargs) -> str | None:
        try:
            client = openai.AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            response = await client.chat.completions.create(
                model="gpt-4o-mini", messages=messages, **kwargs
            )
            return response.choices[0].message.content
        except Exception as e:
            logging.exception(f"OpenAI API error: {e}")
            return None

    @rx.event(background=True)
    async def send_ai_message(self, form_data: dict):
        async with self:
            user_message = form_data.get("ai_input", "").strip()
            if not user_message:
                return
            self.ai_loading = True
            self.ai_chat_messages.append({"role": "user", "content": user_message})
        yield
        response = await self._call_openai(messages=self.ai_chat_messages[-5:])
        async with self:
            if response:
                self.ai_chat_messages.append({"role": "assistant", "content": response})
            else:
                yield rx.toast.error(
                    "AI service is unavailable. Please check your API key and network."
                )
            self.ai_loading = False

    @rx.event(background=True)
    async def generate_slide_content(self):
        async with self:
            if not self.ai_input.strip():
                yield rx.toast.error("Please enter a topic for the slide.")
                return
            self.ai_loading = True
        yield
        prompt = f"Generate content for a presentation slide about: '{self.ai_input}'. Return a JSON object with 'title' (string) and 'content' (string, markdown format)."
        response = await self._call_openai(
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
        )
        async with self:
            if response:
                try:
                    data = json.loads(response)
                    self.slides[self.current_slide]["title"] = data.get(
                        "title", "Untitled"
                    )
                    self.slides[self.current_slide]["content"] = data.get("content", "")
                    yield rx.toast.success("Slide content generated!")
                except json.JSONDecodeError as e:
                    logging.exception(f"Failed to parse AI response: {e}")
                    yield rx.toast.error("Failed to parse AI response.")
            else:
                yield rx.toast.error(
                    "AI service is unavailable. Please check your API key and network."
                )
            self.ai_loading = False

    @rx.event(background=True)
    async def improve_slide_content(self):
        async with self:
            current_content = self.slides[self.current_slide]["content"]
            if not current_content.strip():
                yield rx.toast.error("Current slide has no content to improve.")
                return
            self.ai_loading = True
        yield
        prompt = f"Improve the following slide content. Keep it concise and professional. Content: '{current_content}'. Return a JSON object with a single key 'improved_content'."
        response = await self._call_openai(
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
        )
        async with self:
            if response:
                try:
                    data = json.loads(response)
                    self.slides[self.current_slide]["content"] = data.get(
                        "improved_content", current_content
                    )
                    yield rx.toast.success("Slide content improved!")
                except json.JSONDecodeError as e:
                    logging.exception(f"Failed to parse AI response: {e}")
                    yield rx.toast.error("Failed to parse AI response.")
            else:
                yield rx.toast.error(
                    "AI service is unavailable. Please check your API key and network."
                )
            self.ai_loading = False

    @rx.event(background=True)
    async def generate_presentation(self):
        async with self:
            if not self.ai_input.strip():
                yield rx.toast.error("Please enter a topic for the presentation.")
                return
            self.ai_loading = True
            self.slides = []
        yield
        prompt = f"Generate a 5-slide presentation on the topic: '{self.ai_input}'. For each slide, provide a title, content (in markdown), and a suitable layout from ['title', 'content', 'two_column']. Return a JSON object with a 'slides' key, which is a list of slide objects."
        response = await self._call_openai(
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
        )
        async with self:
            if response:
                try:
                    data = json.loads(response)
                    new_slides = data.get("slides", [])
                    if new_slides:
                        self.slides = [
                            {
                                "title": s.get("title", ""),
                                "content": s.get("content", ""),
                                "layout": s.get("layout", "content"),
                                "theme": "light",
                                "image": None,
                                "notes": "",
                            }
                            for s in new_slides
                        ]
                        self.current_slide = 0
                        yield rx.toast.success("Presentation generated!")
                    else:
                        yield rx.toast.error("AI failed to generate slides.")
                except json.JSONDecodeError as e:
                    logging.exception(f"Failed to parse AI response: {e}")
                    yield rx.toast.error("Failed to parse AI response.")
            else:
                yield rx.toast.error(
                    "AI service is unavailable. Please check your API key and network."
                )
            self.ai_loading = False

    @rx.var
    def current_slide_data(self) -> Slide:
        if self.slides:
            return self.slides[self.current_slide]
        return {
            "title": "New Presentation",
            "content": "Add a slide to get started.",
            "layout": "title",
            "theme": "light",
            "image": None,
            "notes": "",
        }

    @rx.var
    def total_slides(self) -> int:
        return len(self.slides)