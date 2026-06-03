from typing import Dict, Any
from rich.console import Console
from rich.panel import Panel

class TerminalRenderer:
    def __init__(self):
        self.console = Console()

    def render_welcome(self):
        self.console.print("[bold green]Welcome to Project Echo - AI Interview Assistant[/bold green]")

    def render_ui(self, response_data: Dict[str, Any]) -> None:
        """
        Use the rich library to format and print technical grammar corrections beautifully.
        """
        self.console.print("\n")
        self.console.print(Panel(response_data.get("corrected_sentence", "N/A"), title="[bold green]Corrected Sentence[/bold green]", expand=False))
        
        mistakes = response_data.get("grammar_mistakes", [])
        if mistakes:
            self.console.print("[bold red]Grammar Mistakes:[/bold red]")
            for mistake in mistakes:
                self.console.print(f"  - {mistake}")
        else:
            self.console.print("[bold green]No grammar mistakes detected![/bold green]")
            
        self.console.print(f"\n[bold yellow]Fluency Score:[/bold yellow] {response_data.get('fluency_score', 'N/A')}/10")
        
        tech_score = response_data.get("tech_correctness_score", "N/A")
        tech_feedback = response_data.get("tech_feedback", "N/A")
        self.console.print(f"\n[bold magenta]Tech Correctness Score:[/bold magenta] {tech_score}/10")
        self.console.print(Panel(tech_feedback, title="[bold magenta]Tech Feedback[/bold magenta]", expand=False))
        
        # Positive reinforcement for resolved weaknesses
        resolved_tech = response_data.get("resolved_weak_tech_concepts", [])
        resolved_grammar = response_data.get("resolved_weak_grammar", [])
        
        if resolved_tech or resolved_grammar:
            all_resolved = resolved_tech + resolved_grammar
            self.console.print("\n")
            self.console.print(Panel(
                f"[bold green]🎉 Congratulations! You have successfully resolved these weaknesses:[/bold green]\n"
                f"[bold yellow]{', '.join(all_resolved)}[/bold yellow]",
                title="[blink bold green]Achievement Unlocked[/blink bold green]",
                border_style="green",
                expand=False
            ))

        self.console.print(Panel(response_data.get("next_question", "N/A"), title="[bold blue]Next Question[/bold blue]", expand=False))
        self.console.print("\n")

    def print(self, message: str):
        self.console.print(message)
