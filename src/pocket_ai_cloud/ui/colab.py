"""Interface de chat dentro do notebook (plano, §8.1/§8.2).

Widgets Jupyter fundamentais numa só coluna (utilizável por toque em
ecrãs estreitos). Se os widgets não estiverem disponíveis — por exemplo
num navegador móvel problemático — existe o modo simples com `input()`.
Compatibilidade móvel perfeita não é declarada sem teste real.
"""

from __future__ import annotations

import html
from typing import Callable, Optional

from ..backends.base import BackendError
from ..chat.engine import ChatEngine


def widgets_available() -> bool:
    try:
        import ipywidgets  # noqa: F401

        return True
    except Exception:
        return False


def build_chat_ui(engine: ChatEngine):
    """Constrói e devolve o widget de chat (requer ipywidgets)."""
    import ipywidgets as widgets

    status = widgets.HTML(value=f"<b>{html.escape(engine.status_line())}</b>")
    output = widgets.Output(layout=widgets.Layout(width="100%"))
    box = widgets.Textarea(
        placeholder="Escreve a tua mensagem…",
        layout=widgets.Layout(width="100%", height="80px"),
    )
    send_button = widgets.Button(description="Enviar", button_style="primary")
    clear_button = widgets.Button(description="Limpar conversa")
    buttons = widgets.HBox([send_button, clear_button])

    def refresh_status() -> None:
        status.value = f"<b>{html.escape(engine.status_line())}</b>"

    def on_send(_button) -> None:
        text = box.value
        with output:
            try:
                turn = engine.send(text)
            except BackendError as exc:
                print(f"Erro: {exc}")
                return
            print(f"Tu: {turn.user_text}")
            print(f"Modelo: {turn.assistant_text}")
            if turn.result.elapsed_seconds is not None:
                print(
                    f"[{turn.result.completion_tokens} tokens em "
                    f"{turn.result.elapsed_seconds:.1f}s]"
                )
        box.value = ""
        refresh_status()

    def on_clear(_button) -> None:
        engine.clear()
        output.clear_output()
        refresh_status()

    send_button.on_click(on_send)
    clear_button.on_click(on_clear)
    return widgets.VBox([status, output, box, buttons])


def chat_loop_input(
    engine: ChatEngine,
    *,
    input_fn: Callable[[str], str] = input,
    print_fn: Callable[[str], None] = print,
) -> None:
    """Modo simples sem widgets: `limpar` limpa, `sair` termina."""
    print_fn(engine.status_line())
    print_fn("Escreve a mensagem ('limpar' limpa a conversa, 'sair' termina).")
    while True:
        try:
            text = input_fn("Tu: ")
        except (EOFError, KeyboardInterrupt):
            print_fn("")
            return
        command = text.strip().lower()
        if command in ("sair", "exit", "quit"):
            return
        if command == "limpar":
            engine.clear()
            print_fn("Conversa limpa. O modelo continua carregado.")
            continue
        try:
            turn = engine.send(text)
        except BackendError as exc:
            print_fn(f"Erro: {exc}")
            continue
        print_fn(f"Modelo: {turn.assistant_text}")
