# from services.config.workout_config import PROMPT


# class LLMCoach:
#     def __init__(self, groq_client):
#         self.client = groq_client
#         self.history = []
#         self.system_prompt = PROMPT

#     def give_feedback(self, event, issue):
#         prompt = f"Event: {event}"

#         if issue:
#             prompt += f" Form Issue: {issue}"

#         messages = [
#             {"role": "system", "content": self.system_prompt},
#             *self.history[-10:],
#             {"role": "user", "content": prompt}
#         ]

#         response = self.client.chat.completions.create(
#             # model="llama-3.3-70b-versatile",
#             model="openai/gpt-oss-120b",
#             messages=messages,
#             temperature=0.4
#         )
        
#         #text = response.choices[0].message.content.strip()
#         content = response.choices[0].message.content
#         text = (content or "").strip() #11111111111111

#         self.history.append({"role": "assistant", "content": text})

#         return text




from services.config.workout_config import PROMPT


class LLMCoach:
    def __init__(self, groq_client):
        self.client = groq_client
        self.history = []
        self.system_prompt = PROMPT

    def give_feedback(self, event, issue):
        prompt = f"Event: {event}"

        if issue:
            prompt += f" Form Issue: {issue}"

        messages = [
            {"role": "system", "content": self.system_prompt},
            *self.history[-10:],
            {"role": "user", "content": prompt}
        ]

        # 1111111111111111111111111111111111111111
        # FIX-11: API timeout, retry control and exception handling

        try:
            response = self.client.with_options(
                max_retries=0
            ).chat.completions.create(
                # model="llama-3.3-70b-versatile",
                model="openai/gpt-oss-20b",
                messages=messages,
                temperature=0.4,
                timeout=8.0,
                reasoning_effort="low",
                max_completion_tokens=512
            )

            # Safely handle empty or None responses
            content = (
                response.choices[0].message.content
                if response.choices else None
            )

            text = (content or "").strip()

        except Exception as error:
            print(
                f"[LLMCoach] Feedback generation failed: "
                f"{type(error).__name__}"
            )
            return ""

        # END FIX-11
        # 1111111111111111111111111111111111111111

        # 1111111111111111111111111111111111111111
        # FIX-12: Do not save empty feedback in history

        if not text:
            return ""

        # END FIX-12
        # 1111111111111111111111111111111111111111

        # 1111111111111111111111111111111111111111
        # FIX-13: Maintain proper and bounded conversation history

        self.history.append({
            "role": "user",
            "content": prompt
        })

        self.history.append({
            "role": "assistant",
            "content": text
        })

        self.history = self.history[-10:]

        # END FIX-13
        # 1111111111111111111111111111111111111111

        return text