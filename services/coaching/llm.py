from services.config.workout_config import PROMPT


class LLMCoach:
    def __init__(self, groq_client):
        self.client = groq_client
        self.history = []
        self.system_prompt = PROMPT

    def _fallback_feedback(self, event, issue):
        if event == "workout_started":
            return "Let's start strong, stay focused, and make every repetition count!"
        if event == "set_completed":
            return "Great job finishing that set! Stay locked in and keep pushing."
        if event == "workout_completed":
            return "Awesome work today! You crushed your session—recover well!"
        if event == "no_pose_detected":
            return "Please step clearly into the camera frame so I can track your form."
        if issue:
            return "Watch your posture and keep each movement smooth and controlled."
        return "Keep going—steady rhythm and clean form!"

    def give_feedback(self, event, issue):
        prompt = f"Event: {event}"

        if issue:
            prompt += f" Form Issue: {issue}"

        messages = [
            {"role": "system", "content": self.system_prompt},
            *self.history[-10:],
            {"role": "user", "content": prompt},
        ]

        try:
            response = self.client.with_options(max_retries=0).chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=messages,
                temperature=0.4,
                timeout=8.0,
                reasoning_effort="low",
                max_completion_tokens=256,
            )
            content = response.choices[0].message.content if response.choices else None
            text = (content or "").strip()
        except Exception as error:
            print(f"[LLMCoach] Feedback generation failed: {type(error).__name__}", flush=True)
            text = ""

        if not text:
            return self._fallback_feedback(event, issue)

        self.history.append({"role": "user", "content": prompt})
        self.history.append({"role": "assistant", "content": text})
        self.history = self.history[-10:]

        return text
