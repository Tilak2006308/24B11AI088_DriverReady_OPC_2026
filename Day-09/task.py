"""Day 09: keep a bounded conversation history."""


class ConversationMemory:
    def __init__(self, system_prompt, max_turns=3):
        self.system_prompt = system_prompt
        self.max_turns = max_turns
        self.messages = []

    def add_turn(self, user_text, assistant_text):
        self.messages.extend([
            {"role": "user", "content": user_text},
            {"role": "assistant", "content": assistant_text},
        ])
        self.messages = self.messages[-self.max_turns * 2:]

    def build(self):
        return [{"role": "system", "content": self.system_prompt}, *self.messages]

    def reset(self):
        self.messages.clear()


if __name__ == "__main__":
    memory = ConversationMemory("Answer only from the current inventory.", max_turns=2)
    for number in range(1, 4):
        memory.add_turn(f"Question {number}", f"Answer {number}")
    for message in memory.build():
        print(message)
