"""50 test questions for owasp_llm_top10_2025.pdf.

Each line is: (question, pages, answer)
- pages  : PDF pages that contain the answer (the PDF viewer's page number,
           not the number printed on the page)
- answer : text a correct answer should contain. "a|b" means a OR b.
"""

PDF = "owasp_llm_top10_2025.pdf"

QUESTIONS = [
    ("Which license is this document shared under?", [2], "CC BY-SA 4.0"),
    ("Which older risk did Unbounded Consumption grow out of?", [5], "Denial of Service"),
    ("Who signed the letter as the project lead?", [6], "Steve Wilson"),
    ("What is it called when a user gets the model to drop its safety rules completely?", [7], "jailbreak"),
    ("How can hidden instructions on a website attack an LLM?", [7, 8, 9, 24], "indirect"),
    ("What three things does the RAG Triad check?", [8], "groundedness"),
    ("Which CVE affected an LLM-powered email assistant?", [9], "CVE-2024-5184"),
    ("How does payload splitting work in a resume?", [9], "split"),
    ("Why would an attacker use Base64 or emojis?", [10], "evade|bypass"),
    ("What is an adversarial suffix?", [10], "meaningless"),
    ("What does PII stand for?", [11], "personal identifiable|personally identifiable"),
    ("What did the Proof Pudding attack let attackers bypass?", [11], "email filter"),
    ("Which privacy technique adds noise to the data?", [12], "differential privacy"),
    ("How can a model be trained without collecting all the data in one place?", [12], "federated learning"),
    ("Which encryption keeps data confidential while it is being processed?", [13], "homomorphic"),
    ("What is LoRA short for?", [15, 18], "low-rank adaptation"),
    ("Why are model cards not enough to trust a model?", [16], "guarantee"),
    ("What inventory should be kept to track software components?", [17], "software bill of materials|sbom"),
    ("Which attack spread misinformation by directly changing model parameters?", [18], "PoisonGPT"),
    ("Where does the LeftOvers attack recover data from?", [18], "gpu"),
    ("How many Google Play apps were affected by the tampered model attack?", [19], "116"),
    ("What did attackers do after the WizardLM model was removed?", [18], "fake"),
    ("What makes a model a sleeper agent?", [20], "trigger"),
    ("Which risk runs harmful code when a model file is loaded?", [20], "pickl"),
    ("Which tool tracks dataset changes to detect manipulation?", [21], "data version control|dvc"),
    ("What should be monitored during training to notice poisoning?", [21], "training loss"),
    ("What happens if LLM output goes straight into exec or eval?", [23], "remote code execution"),
    ("How is Improper Output Handling different from Overreliance?", [23], "downstream"),
    ("How do you make database operations safe when they use LLM output?", [24], "parameterized|prepared statement"),
    ("Which browser policy reduces the risk of XSS attacks?", [24], "content security polic"),
    ("What can go wrong when a coding AI invents a package that does not exist?", [25, 38], "malware|malicious"),
    ("What are the three root causes of Excessive Agency?", [26], "autonomy"),
    ("Which database permissions are too much for an extension that only reads data?", [27, 28], "delete"),
    ("Why is a tool that runs any shell command risky for an agent?", [27, 28], "any other|other shell|undesirable"),
    ("Which agent actions should a human approve?", [9, 28], "high-impact|high-risk|privileged"),
    ("How can a mailbox assistant be tricked into leaking emails?", [29], "injection"),
    ("Which secrets should never be placed in a system prompt?", [30, 31], "credentials|api key|connection string"),
    ("What daily transaction limit does the banking chatbot example reveal?", [31], "5000"),
    ("Why should privilege separation not be left to the LLM?", [32], "deterministic|auditable"),
    ("What is an embedding inversion attack?", [33], "recover"),
    ("What can go wrong when many user groups share one vector database?", [33, 35], "leak"),
    ("How can white text on a white background fool a hiring system?", [34], "hidden"),
    ("What can answers lose after adding RAG, even if they are more accurate?", [34, 35], "empathy"),
    ("Which airline was sued because of its chatbot?", [36], "Air Canada"),
    ("Why do LLMs hallucinate?", [36], "gaps|statistical pattern"),
    ("What is a Denial of Wallet attack?", [39, 41], "cost|financial"),
    ("How can someone copy a model using only its API?", [40, 41], "synthetic|replicate|shadow model"),
    ("How do you control how many requests one user can send?", [40], "rate limit"),
    ("What should a system do under heavy load instead of failing completely?", [41], "partial functionality|degrade"),
    ("What is glitch token filtering?", [41], "glitch token"),
]

# Not in the document: the app should say it doesn't know
NOT_IN_DOCUMENT = [
    "How much does the OWASP certification exam cost?",
    "Who is the CEO of OpenAI?",
    "How many parameters does GPT-4 have?",
    "Which Indian bank follows this guide?",
    "What is the phone number of OWASP?",
]
