---
{"aidlc_policy": {"activation": "source", "dependencies": [], "id": "responsible-ai-governance", "opt_in": "tfo-standards/01-application-architecture/governance/responsible-ai-governance.opt-in.md", "phases": ["inception", "plan"], "triggers": ["AI systems, responsible AI, or AI governance"]}}
---
# Responsible AI Governance Extension

## Overview

Governance rules ensuring AI systems are fair, transparent, safe, accountable, and compliant with ethical standards and regulations. These complement the Enterprise Agentic AI Framework (AGENTIC-FW rules covering orchestration mechanics, explainability, and human-in-the-loop) and the Security Encryption extension (ENCRYPT rules covering PII anonymization, prompt injection, and output validation) with broader Responsible AI governance that applies to any system using LLMs, AI agents, or automated decision-making.

Controls RAI-14 through RAI-25 additionally align the harness with enterprise AI governance standards covering AI determination/registration and accountability, value-chain roles, prohibited-practice screening, formal Responsible AI Assessment with residual-risk acceptance, Generative AI / Foundation-Model governance, data sourcing and data-for-AI quality, and a full AI Technical Documentation dossier for high-risk products.

Controls RAI-26 through RAI-39 extend the harness to the Agentic AI Compliance layer and the AI lifecycle: Foundation Model review/inventory/monitoring, Agentic AI Framework risk inventory, Agentic AI Platform governance (features, platform risk management, platform technical documentation, developer enablement), AI literacy and competence, agent appropriateness and business-value alignment, agent-specific and multi-agent evaluation metrics, decommissioning and retirement, technical/functional resource risk management, third-party AI usage and instructions-of-use adherence, platform monitoring continuity/failover, non-AI alternatives and control-failure consideration, governance roles/review gates (RACI), and category-specific transparency obligations (deep fakes, synthetic/public-interest content, emotion recognition/biometric categorization). These reflect Agentic AI Compliance, AI Roles and Responsibilities, and AI Risk Management enterprise standards.

**Enforcement**: Applied during Requirements Analysis, Application Design, NFR Design, Code Generation, and Build & Test stages when AI/ML components are being designed or implemented.

---

## Rule RAI-01: Fairness and Bias Detection

**Rule**: AI systems that make or influence decisions affecting users MUST be tested for bias and monitored for discriminatory outcomes:

**Design-Time Requirements**:
- Identify protected attributes relevant to the system (race, gender, age, disability, religion, national origin, sexual orientation)
- Document which system outputs could have disparate impact on protected groups
- Design evaluation datasets that include representative samples across protected groups
- Define fairness metrics appropriate to the use case (see below)

**Fairness Metrics** (select at least one appropriate to use case):
- **Demographic Parity**: Positive outcome rates are approximately equal across groups
- **Equalized Odds**: True positive and false positive rates are approximately equal across groups
- **Individual Fairness**: Similar individuals receive similar outcomes regardless of group membership
- **Counterfactual Fairness**: Outcome would not change if the individual's protected attribute were different

**Testing Requirements**:
- Bias testing MUST be performed before production deployment
- Test prompts/inputs MUST include variations across protected attributes (e.g., name variations suggesting different demographics)
- Document bias testing results with pass/fail per metric and per group
- If bias is detected, implement mitigation (prompt engineering, output calibration, or training data balancing) and re-test

**Production Monitoring**:
- Monitor outcome distributions across user demographics (where available) on a monthly cadence
- Alert when outcome rates diverge by more than a defined threshold across groups (default: 10% relative difference)
- Maintain a bias incident log for tracking and remediation

**Verification**:
- Protected attributes relevant to the system are documented
- Bias testing is performed before production deployment with documented results
- At least one fairness metric is defined and measured
- Production monitoring for outcome disparities is configured
- Mitigation steps are documented when bias is detected

---

## Rule RAI-02: Transparency and AI Disclosure

**Rule**: Users MUST be informed when they are interacting with AI systems or when AI significantly influences decisions affecting them:

**Disclosure Requirements**:
- **AI interaction disclosure**: Users MUST be clearly notified when they are communicating with an AI agent (not a human). Disclosure MUST appear before or at the start of the interaction — not buried in terms of service
- **AI-generated content marking**: Content generated by AI MUST be identifiable as AI-generated where it could be mistaken for human-authored content (e.g., emails, reports, recommendations)
- **Decision influence disclosure**: When AI contributes to a decision affecting a user (hiring, resource allocation, access decisions), the user MUST be informed that AI was involved in the decision process
- **Capability and limitation disclosure**: AI systems MUST communicate their limitations — what they cannot do, when they might be wrong, and when users should seek human expertise

**Documentation Requirements**:
- **Model/System Card**: Every AI system MUST have a documented system card containing:
  - System purpose and intended use
  - Input/output specifications
  - Known limitations and failure modes
  - Training data summary (sources, size, date range) — or for LLM-based systems, the model provider and version
  - Performance metrics on representative benchmarks
  - Bias evaluation results
  - Intended users and out-of-scope uses

**Verification**:
- AI disclosure is visible to users before or at the start of AI interaction
- AI-generated content is marked or identifiable
- System card documentation exists for each AI component
- Known limitations are documented and accessible
- Users are informed when AI influences decisions affecting them

---

## Rule RAI-03: Content Safety and Toxicity Filtering

**Rule**: AI systems that generate text, images, or other content MUST implement content safety controls to prevent harmful outputs:

**Input Moderation**:
- User inputs MUST be scanned for content that could elicit harmful AI responses (manipulation attempts, requests for dangerous information, hate speech prompts)
- Input moderation MUST reject or sanitize inputs that attempt to generate: violence instructions, self-harm content, illegal activities, hate speech, CSAM, or personally threatening content
- Moderation MUST NOT over-filter legitimate use cases — false positive rate should be monitored

**Output Filtering**:
- AI outputs MUST be scanned before delivery to users for: toxic language, hate speech, explicit sexual content, violence glorification, dangerous misinformation, and personally identifiable information leakage
- Content filters MUST operate at the application layer (not rely solely on the LLM provider's built-in filters)
- Filtered content MUST be replaced with a safe response explaining why the content was blocked
- Filter bypass attempts MUST be logged as security incidents

**Category-Specific Rules**:
| Content Category | Action | Severity |
|---|---|---|
| Violence instructions | Block + log | Critical |
| Self-harm / suicide | Block + escalate to human | Critical |
| Hate speech / discrimination | Block + log | High |
| Explicit sexual content | Block + log | High |
| Dangerous misinformation (medical, legal, financial) | Flag for human review | High |
| Mild profanity / off-topic | Contextual (block or allow based on use case) | Low |

**Verification**:
- Input moderation pipeline exists and is active
- Output filtering scans all AI-generated content before delivery
- Content filter operates at the application layer (not only provider-side)
- Blocked content is replaced with a safe user-facing message
- Filter bypass attempts are logged
- False positive rate is monitored and kept below acceptable threshold

---

## Rule RAI-04: AI Accountability Framework

**Rule**: Every AI system MUST have clear ownership, incident response procedures, and change governance:

**Ownership**:
- Every AI system MUST have a designated **AI System Owner** (a named individual or role) accountable for the system's behavior
- The AI System Owner is responsible for: ensuring compliance with RAI rules, approving model/prompt changes, responding to incidents, and authorizing production deployments
- AI System Owner MUST be documented in the system card and accessible to all team members

**Incident Response**:
- Define AI-specific incident types: hallucination in production, biased decision discovered, content safety failure, prompt injection breach, model performance degradation
- Incident response procedure MUST include: detection → assessment → containment → remediation → post-mortem
- Severity classification for AI incidents:
  - **Critical**: User harm, legal liability, data breach via AI — immediate response (<1 hour)
  - **High**: Biased decisions affecting users, repeated hallucinations, safety filter bypass — response within 4 hours
  - **Medium**: Quality degradation, edge case failures, minor inaccuracies — response within 24 hours
- Post-mortems MUST be conducted for all Critical and High AI incidents

**Change Management**:
- Model version changes, prompt modifications, and system parameter updates MUST follow a defined change management process
- Changes MUST be tested against regression benchmarks before production deployment
- Rollback capability MUST exist for all AI component changes (model version, prompts, system configuration)
- A model/prompt registry MUST track: version, deployment date, change rationale, approval, and performance metrics

**Verification**:
- AI System Owner is designated and documented
- AI incident response procedure exists with severity classification
- Post-mortems are conducted for Critical/High incidents
- Change management process exists for model/prompt/config changes
- Rollback capability is verified for AI component changes
- Model/prompt registry tracks versions with deployment history

---

## Rule RAI-05: Model Performance and Drift Monitoring

**Rule**: AI systems in production MUST be continuously monitored for performance degradation and distributional drift:

**Output Quality Monitoring**:
- Define quality metrics appropriate to the use case (accuracy, relevance, helpfulness, factual correctness)
- Measure quality metrics on a sample of production outputs at minimum weekly cadence
- Alert when quality metrics drop below defined thresholds (baseline established during pre-production evaluation)
- Track user feedback signals (thumbs up/down, corrections, escalations to human) as quality proxies

**Input Distribution Monitoring**:
- Monitor input characteristics (topic distribution, language, complexity, length) for drift from training/evaluation distribution
- Alert when input distribution shifts significantly from baseline (indicates the system is receiving queries it wasn't designed for)
- Log out-of-distribution inputs for periodic review

**Response Consistency**:
- Monitor response variance — significant changes in output patterns (length, tone, formatting) without corresponding system changes indicate upstream model drift
- Track LLM provider model updates and correlate with quality metric changes

**Alerting Thresholds**:
- Quality metric drop: >5% degradation from 30-day rolling average → alert
- Input distribution shift: statistically significant change in topic/complexity distribution → alert
- User negative feedback rate: >15% of interactions → alert
- Escalation rate increase: >20% increase from baseline → alert

**Verification**:
- Quality metrics are defined and measured regularly (minimum weekly)
- Input distribution monitoring is configured
- Alerts are configured for quality degradation and distribution shift
- User feedback signals are captured and tracked
- LLM provider model updates are tracked and correlated with quality changes

---

## Rule RAI-06: Data Quality for AI and RAG Systems

**Rule**: AI systems that use retrieval-augmented generation (RAG) or context injection MUST ensure data quality:

**Source Quality**:
- All knowledge base documents MUST have metadata: source, author/authority, creation date, last review date, confidence level
- Documents MUST be reviewed for accuracy on a defined cadence (default: quarterly for active knowledge bases)
- Stale documents (not reviewed within the defined cadence) MUST be flagged and deprioritized in retrieval
- Authoritative sources (official documentation, verified databases) MUST be ranked higher than informal sources (forum posts, unverified articles)

**Contradiction Handling**:
- When retrieved context contains contradictory information, the system MUST: prefer the more authoritative source, prefer the more recent source, or explicitly communicate the contradiction to the user
- The system MUST NOT silently choose one side of a contradiction without disclosure
- Contradiction detection logic MUST be implemented in the retrieval pipeline

**Ingestion Quality**:
- Documents ingested into knowledge bases MUST be validated for: format correctness, encoding, completeness, and relevance to the domain
- Duplicates MUST be detected and deduplicated before ingestion
- Embedding quality MUST be verified (spot-check retrieval accuracy after ingestion)
- Poisoned or adversarial documents MUST be detectable (anomaly detection on ingestion patterns)

**Freshness Requirements**:
- Define maximum acceptable age per document category (e.g., policy docs: 6 months, technical docs: 12 months, legal: per regulation)
- Retrieval results MUST include source date — enable users to assess freshness
- Systems MUST NOT present stale information as current without disclosure

**Verification**:
- Knowledge base documents have required metadata (source, date, authority)
- Document review cadence is defined and tracked
- Source authority ranking is implemented in retrieval
- Contradiction handling logic exists in the pipeline
- Ingestion validates format, completeness, and detects duplicates
- Freshness requirements are defined per document category
- Retrieval results include source date information

---

## Rule RAI-07: User Consent and Agency

**Rule**: Users MUST have meaningful control over AI interactions that affect them:

**Opt-Out**:
- Users MUST be able to opt out of AI-driven processing where a non-AI alternative exists
- Opt-out MUST NOT result in degraded service quality for core functionality (AI can be optional enhancement, not a gate)
- Opt-out preferences MUST be persisted and respected across sessions

**Human Escalation**:
- Users MUST be able to request human assistance at any point during an AI interaction
- Human escalation MUST be accessible with a single action (button, command, or clear verbal request)
- Escalation MUST transfer context — the human agent MUST receive the conversation history
- Maximum wait time for human escalation MUST be defined and communicated to the user

**Right to Explanation**:
- When AI makes or contributes to a decision affecting a user, the user MUST be able to request an explanation
- Explanations MUST be provided in plain language understandable to a non-technical user
- Explanations MUST include: what factors influenced the decision, what data was used, and how to contest the decision
- Explanation capability MUST be designed into the system (not retrofitted)

**Consent for AI Processing**:
- For sensitive decisions (employment, financial, access control), explicit user consent for AI involvement MUST be obtained
- Consent MUST be informed (user understands AI is involved and what it does)
- Consent MUST be revocable (user can withdraw consent and request human-only processing)

**Verification**:
- Opt-out mechanism exists for AI-driven processing
- Human escalation is available and accessible within one action
- Context is transferred to human agent on escalation
- Right to explanation is implemented for AI-driven decisions
- Explanations are in plain language with factors, data, and contestation path
- Consent is obtained for AI involvement in sensitive decisions

---

## Rule RAI-08: Adversarial and Robustness Testing

**Rule**: AI systems MUST undergo adversarial testing before production deployment to validate robustness against attacks and edge cases:

**Red-Teaming Requirements**:
- Conduct adversarial testing (red-teaming) of the AI system before initial production deployment and before major releases
- Red-team testing MUST cover: prompt injection attacks, jailbreak attempts, social engineering of the AI, manipulation to produce harmful content, and extraction of system prompts or training data
- Red-team findings MUST be documented with severity, reproduction steps, and mitigations
- Critical red-team findings MUST be resolved before production deployment

**Jailbreak Resistance**:
- Test resistance against known jailbreak techniques (DAN prompts, role-playing attacks, encoding tricks, multi-turn manipulation)
- System MUST maintain safety boundaries even under adversarial pressure
- Test that content safety filters cannot be bypassed through creative prompting

**Output Consistency**:
- Test that semantically equivalent inputs produce consistent outputs (rephrasing the same question should yield the same answer)
- Test boundary conditions: very long inputs, empty inputs, special characters, multi-language inputs, and format edge cases
- Document inconsistencies and define acceptable variance thresholds

**Regression Testing**:
- Maintain an adversarial test suite that runs on every prompt/model change
- Test suite MUST include: previously-discovered attack vectors, known jailbreaks, edge cases from production incidents
- Regression test pass is a blocking gate for deployment

**Verification**:
- Red-team testing is completed before production deployment
- Jailbreak resistance is validated against known attack techniques
- Red-team findings are documented with severity and mitigations
- Critical findings are resolved before deployment
- Adversarial regression test suite exists and runs in CI
- Output consistency is tested across rephrased inputs

---

## Rule RAI-09: AI Safety Boundaries and Kill-Switch

**Rule**: AI systems MUST have defined operational boundaries and mechanisms to halt AI operations in emergencies:

**Autonomy Boundaries**:
- Define explicitly what actions the AI system is NEVER permitted to take without human approval, regardless of confidence level:
  - Financial transactions above a defined threshold
  - Deletion of user data or production data
  - Production deployments or infrastructure changes
  - Communications to external parties on behalf of the organization
  - Decisions with legal implications (termination, compliance reporting)
  - Access grant/revocation for other users
- Autonomy boundaries MUST be enforced in code (not just documented) — the system MUST be technically unable to bypass them

**Emergency Stop (Kill-Switch)**:
- Every AI system MUST have an emergency stop mechanism that:
  - Can be triggered by authorized operators within 60 seconds
  - Immediately halts all AI-driven processing and decision-making
  - Falls back to a safe default state (queue for human processing or graceful error)
  - Does NOT cause data loss or corruption when triggered
  - Is regularly tested (minimum quarterly) to verify it functions correctly
- Kill-switch activation MUST be logged with timestamp, triggering operator, and reason

**Escalation Criteria**:
- Define automatic escalation triggers when AI behavior indicates problems:
  - Confidence score below threshold on consecutive requests
  - Error rate exceeding normal baseline
  - Content safety filter triggered repeatedly in short timeframe
  - User complaints exceeding threshold
  - Anomalous output patterns detected
- Escalation actions: alert operations team, reduce autonomy (require human approval), or activate kill-switch depending on severity

**Verification**:
- Forbidden action categories are explicitly documented and enforced in code
- Kill-switch mechanism exists and can halt AI operations within 60 seconds
- Kill-switch is tested quarterly with documented results
- Kill-switch activation does not cause data loss
- Automatic escalation triggers are defined with corresponding actions
- Autonomy boundaries are enforced technically (not just policy)

---

## Rule RAI-10: Intellectual Property Protection

**Rule**: AI systems MUST respect intellectual property rights and prevent generation of infringing content:

**Copyright Protection**:
- AI systems MUST NOT reproduce copyrighted content verbatim (threshold: no more than 30 consecutive words from any single source)
- When AI generates content inspired by specific sources, attribution MUST be provided
- AI-generated code MUST NOT reproduce licensed code verbatim without complying with the license terms
- Users MUST be informed that AI-generated content requires IP review before external publication

**License Compliance**:
- Training data and knowledge base content MUST comply with applicable licenses
- Content with restrictive licenses (CC-NC, proprietary) MUST NOT be used to generate commercial outputs without compliance verification
- Document the licensing status of all data sources used in RAG/knowledge bases

**Attribution**:
- When AI responses draw from identifiable sources, provide attribution (inline citation or source list)
- AI-generated code that substantially reproduces patterns from open-source projects MUST include appropriate license headers
- Mark AI-generated content clearly so downstream users can perform their own IP assessment

**Verification**:
- No verbatim reproduction of copyrighted content exceeding 30 consecutive words
- Attribution is provided when sources are identifiable
- Knowledge base content licensing is documented
- AI-generated content is marked for IP review before external distribution
- License compliance is verified for data sources used in RAG systems

---

## Rule RAI-11: Environmental Sustainability

**Rule**: AI systems MUST consider computational efficiency and environmental impact in design and operation:

**Model Selection**:
- Use the smallest/most efficient model that meets the quality requirements for each task
- Simple tasks (classification, extraction, formatting) MUST NOT use large frontier models when smaller models achieve equivalent accuracy
- Document model selection rationale including efficiency considerations

**Compute Optimization**:
- Implement token budget management — define maximum input and output tokens per request type
- Use caching for repeated or similar queries (semantic cache where applicable)
- Batch non-urgent requests when possible to improve throughput efficiency
- Implement tiered model routing: simple queries → small model, complex queries → larger model

**Monitoring and Reporting**:
- Track compute costs per AI feature/endpoint (tokens consumed, API costs, infrastructure costs)
- Report AI compute costs alongside business metrics to enable cost-per-value assessment
- Alert when compute costs exceed budget thresholds
- Review cost efficiency quarterly and optimize (prompt optimization, model downsizing, caching improvements)

**Verification**:
- Model selection considers efficiency (not always defaulting to the largest available model)
- Token budgets are defined per request type
- Caching is implemented for repeated/similar queries
- Compute costs are tracked and reported per feature
- Cost efficiency is reviewed on a quarterly cadence

---

## Rule RAI-12: Regulatory Compliance Mapping

**Rule**: AI systems MUST be assessed against applicable regulations and standards:

**EU AI Act Classification**:
- Assess the AI system's risk category:
  - **Unacceptable Risk**: Social scoring, real-time biometric surveillance, manipulation — PROHIBITED
  - **High Risk**: Employment decisions, credit scoring, critical infrastructure, law enforcement — full compliance required
  - **Limited Risk**: Chatbots, emotion recognition — transparency obligations
  - **Minimal Risk**: Spam filters, game AI — no specific obligations
- Document the risk classification with rationale
- High-risk systems MUST maintain: technical documentation, conformity assessment, registration in EU database, post-market monitoring

**NIST AI Risk Management Framework (AI RMF)**:
- **Govern**: Establish AI governance structure, policies, and accountability
- **Map**: Identify and document AI risks, intended context, and stakeholders
- **Measure**: Assess AI system performance, fairness, safety, and reliability with defined metrics
- **Manage**: Implement controls to mitigate identified risks and monitor effectiveness

**Industry-Specific Requirements**:
- Healthcare AI: FDA/MDR compliance for clinical decision support, HIPAA for health data
- Financial AI: Fair lending laws (ECOA, FHA), model risk management (SR 11-7/SS1/23), explainability for credit decisions
- Employment AI: EEOC guidance on AI hiring tools, local laws (NYC Local Law 144), bias auditing requirements

**Documentation**:
- Maintain a regulatory compliance register for each AI system listing: applicable regulations, compliance status, evidence, and responsible party
- Update compliance register when regulations change or system scope changes
- Compliance register MUST be reviewed at minimum annually

**Verification**:
- EU AI Act risk classification is documented with rationale
- High-risk systems have required technical documentation
- NIST AI RMF functions (Govern, Map, Measure, Manage) are addressed
- Industry-specific regulations are identified and compliance tracked
- Regulatory compliance register exists and is reviewed annually
- Changes in regulation trigger re-assessment of compliance status

---


## Rule RAI-13: Human by Design

**Rule**: AI systems MUST be designed with a human-centered approach that prioritizes the welfare, safety, dignity, rights, and interests of people affected by the system:

**Human-Centered Design**:
- Identify the people affected by the AI system, including users, operators, customers, employees, and indirectly impacted groups
- Design AI systems to support human goals, decision-making, accessibility, productivity, and wellbeing
- Ensure AI systems augment human capability and do not remove human judgment where meaningful oversight is required
- Provide clear user experiences that make AI involvement understandable, predictable, and controllable
- Avoid manipulative, coercive, deceptive, or emotionally exploitative design patterns

**Human Impact Assessment**:
- Assess potential physical, emotional, social, financial, legal, reputational, and operational harms before deployment
- Evaluate whether the AI system could negatively impact human rights, dignity, autonomy, privacy, fairness, or access to essential services
- Consider impacts on vulnerable, marginalized, or high-risk populations
- Document expected benefits, potential harms, affected populations, and mitigation measures
- Reassess human impact when the use case, model, data, user population, or operating environment changes materially

**Human Oversight and Agency**:
- Define when human review, approval, escalation, or intervention is required based on the risk and impact of the AI output
- Provide users with meaningful control where appropriate, including the ability to review, override, reject, or appeal AI-assisted decisions
- Ensure humans responsible for oversight have sufficient context, training, authority, and time to intervene effectively
- Clearly communicate AI limitations, uncertainty, and appropriate use boundaries to reduce over-reliance
- Fully automated decisioning in high-impact contexts MUST NOT be used unless explicitly approved through governance and risk review

**Safety and Harm Prevention**:
- Implement safeguards to prevent outputs or actions that could cause physical, emotional, discriminatory, financial, or operational harm
- Test for foreseeable misuse, harmful recommendations, unsafe escalation paths, and inappropriate behavioral influence
- Ensure AI systems do not generate or reinforce degrading, dehumanizing, abusive, or dignity-harming content
- Provide safe fallback behavior when the AI system is uncertain, unsupported, or operating outside approved boundaries
- Escalate high-risk interactions to qualified human support where harm, distress, rights impact, or safety risk may be present

**Inclusion and Accessibility**:
- Design AI systems to be accessible and usable by people with diverse abilities, languages, literacy levels, cultures, and technical familiarity
- Evaluate whether system behavior, user experience, or outputs could exclude or disadvantage specific user groups
- Provide understandable explanations, instructions, and disclosures appropriate to the audience
- Support inclusive feedback channels for users to report issues, harms, bias, or barriers to use
- Incorporate feedback from affected users or representative stakeholders where feasible

**Monitoring and Reporting**:
- Monitor user feedback, complaints, incidents, escalations, and harm indicators after deployment
- Track metrics related to user trust, usability, accessibility, override rates, appeal outcomes, and reported harms
- Report material human impact risks, incidents, and mitigation actions to appropriate governance stakeholders
- Review human impact and safeguard effectiveness on a defined cadence based on system risk
- Update design, controls, documentation, and user guidance when human impact risks are identified

**Verification**:
- Affected human stakeholders and user groups are identified and documented
- Human impact assessment is completed before deployment
- Potential impacts to safety, wellbeing, rights, dignity, autonomy, and access are assessed
- Human oversight requirements are defined based on risk and impact
- Users have appropriate transparency, control, appeal, or escalation options
- Safeguards are implemented to prevent physical, emotional, discriminatory, financial, operational, or dignity-related harm
- Accessibility and inclusion considerations are documented
- Feedback, complaints, incidents, and harm indicators are monitored after deployment
- Human impact review occurs on a defined cadence and after material system changes

---

## Rule RAI-14: AI Determination and Registration

**Rule**: Before development progresses and before any deployment, the team MUST formally determine whether the solution/system meets the definition of AI and register it in the appropriate inventory.

**AI Determination**:
- Assess the system against the AI definition criteria. If the answer is "yes" to ANY of the following, the system is treated as AI:
  - Machine-based system performing functions that simulate human intelligence (learning, perception, reasoning)
  - Generates predictions, content, recommendations, or decisions by responding dynamically to inputs
  - Collects and processes raw sensory data from a physical environment
  - Understands/learns from inputs without direct human intervention, or uses self-learning technologies (ML, deep learning, neural networks)
  - Uses any AI technology or AI model as an input or component deriving from explicit or implicit objectives
  - Is designed to operate with varying degrees of autonomy or adaptiveness
- If in doubt, the system MUST be declared as using AI and proceed to risk screening
- A system marketed or described as "AI" MUST be treated as AI regardless of technical criteria
- Document the determination outcome and rationale

**Registration**:
- Register the AI Work Product in the appropriate inventory before deployment: internal application (AIR), asset (ARC), Accenture client opportunity (MMS), or Avanade client opportunity (Client365)
- For AI Agents, additionally register high-risk agents (and store their AI Risk Management Report) in the Workbench for AI Compliance and Governance; where the operating model does not require direct agent registration (e.g., Avanade), apply appropriate judgment to assess for risk and escalate through established Responsible AI channels — absence of registration does not remove the obligation to comply
- Where a platform allows AI/agent deployment without registration, the team MUST still self-identify high-risk use cases and register them for compliance governance
- Record the determination at the required lifecycle gate (e.g., before opportunity Stage 2, before R&D/operational assessment)

**Verification**:
- AI determination is documented with the criteria assessed and the rationale
- Systems marketed as "AI" are treated as AI regardless of technical criteria
- The AI Work Product is registered in the correct inventory (AIR/ARC/MMS/Client365) before deployment
- High-risk use cases on no-registration platforms are self-identified and registered

---

## Rule RAI-15: Accountable Executive and Value-Chain Role Assignment

**Rule**: Every AI Work Product MUST have a named Accountable Executive, and the organization's role(s) in the AI value chain MUST be classified so the applicable obligations are known.

**Accountable Executive**:
- Assign a named Accountable Executive appropriate to the context (e.g., Primary Opportunity Lead, Delivery Lead, Asset Owner, Application Owner)
- The Accountable Executive is responsible for registration, AI determination, screening, assessment, technical documentation, and post-deployment adherence
- The Accountable Executive obtains specialist advice (lead data scientist, CoE) where needed

**Value-Chain Role Classification**:
- Classify the organization's role for the AI Work Product and apply the corresponding obligations. Roles may be cumulative:
  - **Developer**: builds the product (wholly/partially) with no intent to place on market under own name — MUST build so downstream Providers/Deployers/End-users can comply
  - **Provider**: develops (or has developed) and places on market / puts into service under own name or trademark
  - **Deployer**: implements and operates the product for end-users under own authority — MUST follow the Provider's instructions of use
  - **Distributor**: resells a third-party product as-is (no modification/fine-tuning) — MUST verify Provider transparency/documentation obligations are met
  - **End-User**: interacts with the product; MUST use it lawfully, ethically, and responsibly
- Where the organization acts in multiple roles simultaneously, cumulatively fulfill all associated obligations
- Note: modifying or fine-tuning a product, or placing it on the market under own name, escalates a Developer/Deployer to Provider obligations

**Verification**:
- A named Accountable Executive is documented for the AI Work Product
- The value-chain role(s) are classified and documented
- Cumulative obligations are identified where multiple roles apply
- Role escalation triggers (fine-tuning, own-brand placement) are assessed

---

## Rule RAI-16: Prohibited-Practice Screening

**Rule**: The AI Work Product MUST be screened for restricted/prohibited practices, which MUST be avoided unless reviewed and granted written approval by the designated compliance authority (e.g., Sr. Director, Data & AI Compliance / RAI CoE), regardless of risk rating.

**Restricted Practices Requiring Written Approval**:
1. Subliminal or manipulative techniques
2. Exploitation of vulnerable groups
3. Social scoring
4. Remote biometric identification systems
5. Biometric categorization systems
6. Facial-recognition databases (untargeted scraping)
7. Emotion inference
8. Risk assessment of likelihood of criminal offence

**Screening Process**:
- Screen every AI Work Product against the restricted-practice list at design time and on material change
- If any restricted practice is present, halt and obtain documented written approval before proceeding — approval is required regardless of the overall risk rating
- Complete the Responsible AI Screening questions to determine potential risk level; a "yes" to any screening question triggers a Responsible AI Assessment (RAI-17)
- Screening focuses on use case and purpose (potential harm to persons, institutions, democracy, environment), not only technical aspects

**Verification**:
- The AI Work Product is screened against all 8 restricted practices
- Any restricted practice present has documented written approval before proceeding
- Responsible AI Screening questions are completed and recorded
- A positive screening result triggers a Responsible AI Assessment
- Screening is repeated on material change

---

## Rule RAI-17: Responsible AI Assessment and Residual-Risk Acceptance

**Rule**: AI Work Products identified as high-risk MUST complete a Responsible AI Assessment and a documented risk-management process, and MUST NOT be deployed until residual risk is formally accepted.

**Risk-Management Process**:
- Identify risks, analyze identified risks, perform testing, identify and adopt suitable risk-management measures, evaluate residual risk, and plan post-market risk management
- The Accountable Executive owns the process; the RAI CoE supports, reviews, and validates completion
- High risk = potential harm to a person, institutions, democracy, or the environment (physical, psychological, financial, economic, social, or fundamental-rights harm)

**Residual-Risk Gate**:
- A high-risk AI Work Product may be deployed or placed on the market ONLY IF residual risk is determined acceptable and documented in a Risk Management Report
- Deployment without documented residual-risk acceptance is prohibited

**Re-Assessment Triggers**:
- Re-complete the Responsible AI Assessment before deploying to a different region, industry, or use-case context
- Re-complete at least annually while the AI Work Product is in use
- Re-complete on material change to model, data, user population, or operating environment

**Verification**:
- High-risk products have a completed Responsible AI Assessment
- The risk-management process (identify → analyze → test → mitigate → evaluate residual → post-market) is documented
- Residual risk is documented and formally accepted before deployment
- Re-assessment occurs on new region/industry/use-case, annually, and on material change
- RAI CoE review/validation is evidenced

---

## Rule RAI-18: Generative AI and Foundation-Model Governance

**Rule**: AI Work Products that use, develop, or fine-tune Generative AI or Foundation / General-Purpose AI Models MUST apply the applicable guardrails and governance escalations.

**Generative AI Guardrails**:
- Apply the mandated operational, design, and contractual mitigations for GenAI (per the applicable legal playbook / Legal guidance) before use or deployment
- Only use authorized platforms/tools with appropriate technical controls for confidential or sensitive input

**Foundation / General-Purpose AI Model Governance**:
- When developing or fine-tuning a Foundation/GPAI model to be placed on the market for third-party use, notify and engage the RAI CoE
- When using a pre-trained Foundation/GPAI model, review the Provider's documentation on inherent data-related risks and assess implications for the intended use case
- Verify that training compute for the model is acceptable for the intended AI Work Product
- Record model information and the rationale for model selection

**Agentic AI**:
- Agentic AI Platforms and products integrating AI Agents MUST comply with the applicable Agentic AI compliance requirements (see the Enterprise Agentic AI Framework / AGENTIC-FW rules) at the Foundation Model, Agentic architecture, and use-case levels

**Verification**:
- GenAI guardrails/mitigations are applied before use or deployment
- Confidential/sensitive input uses only authorized platforms with technical controls
- RAI CoE is engaged for development/fine-tuning of market-facing Foundation/GPAI models
- Pre-trained model data-risk documentation is reviewed and implications assessed
- Model selection rationale and training-compute acceptability are documented
- Agentic AI products are routed to Agentic AI compliance requirements

---

## Rule RAI-19: Data Sourcing and Provenance Governance

**Rule**: All data used to develop or operate an AI Work Product MUST be sourced with verified usage rights and documented provenance, in compliance with policies, client agreements, and applicable law.

**General Sourcing**:
- Source and use data in compliance with policies, processes, usage rights, client agreements, and applicable laws
- Maintain proof of data ownership or usage rights, including license verification for third-party data

**Vendor Data**:
- Prefer existing/approved vendor agreements and confirm their terms cover the intended use case(s)
- Engage procurement due diligence and vendor risk management for new vendors, with additional steps for higher-risk purchases (web data, personal data/PII)

**Open Data**:
- Confirm the intended use case aligns with the license terms before use; escalate uncertainty to Legal

**Web Data** (unless Legal advises otherwise):
- Do NOT source protected information (personal data, IP-protected content such as literary works, photographs, videos, databases)
- Avoid crawling sites recognized as persistently infringing copyright
- Collect only where site terms and conditions permit for ALL intended use cases
- Do NOT bypass technological blocking measures (paywalls, access controls) or interfere with site performance
- Do NOT share raw scraped data with clients
- Engage Legal before initiating any web-data sourcing (manual or automated)

**Client-Procurement Restriction**:
- Do NOT procure data for a client if the client is themselves restricted from procuring it

**Verification**:
- Usage rights / licenses are verified and provenance is documented for all data sources
- Vendor agreements are confirmed to cover the intended use; new vendors pass due diligence
- Open-data license alignment is confirmed
- Web-data sourcing follows the prohibitions and has Legal engagement
- No data is procured for clients where the client is restricted from procuring it

---

## Rule RAI-20: Client Data and Client-Derived Data Handling

**Rule**: Client Data and Client-Derived Data MUST be processed and retained strictly in line with contractual rights and limitations.

**Requirements**:
- Process and retain Client Data and Client-Derived Data (including datasets created from them) per contractual clauses (e.g., "Insights," "data insights," "Technical data")
- Follow the established data-governance procedure for any secondary use of data
- Maintain an inventory of underlying contracts and terms of use relevant to the data

**Verification**:
- Client/Client-Derived Data usage conforms to contractual rights and limitations
- Secondary use follows the required data-governance procedure
- Contracts/terms governing the data are inventoried and accessible

---

## Rule RAI-21: Training and Fine-Tuning Dataset Quality

**Rule**: Datasets used to develop, train, or fine-tune an AI Work Product MUST meet defined data-quality criteria.

**Quality Criteria**:
- Subject to data governance and data management practices
- Relevant, representative, free of errors, and complete for the intended purpose (as relevant to the use case)
- Include characteristics specific to the geographical, contextual, or functional setting of the AI Work Product
- Aligned with intended system behavior for continuous learning after deployment

**Fine-Tuning-Specific**:
- Assess fine-tuning data for potential bias and apply mitigation strategies to prevent discriminatory outcomes
- Validate the quality, accuracy, and completeness of fine-tuning data
- Consult Legal when creating or substantially fine-tuning a foundation model (usage rights, licenses, regulatory conflicts)

**Verification**:
- Development/training/fine-tuning datasets meet the governance and quality criteria
- Datasets include setting-specific characteristics and align with continuous-learning behavior
- Fine-tuning data is assessed for bias with mitigations applied
- Legal is consulted for substantial fine-tuning of foundation models

---

## Rule RAI-22: Synthetic Data Governance

**Rule**: Synthetic data generated or used for model training or fine-tuning MUST be validated and made distinguishable from real data.

**Requirements**:
- Accurately reflect the representativeness (e.g., statistical properties) of the source data and validate for the intended use case
- Do NOT negatively impact model accuracy and resiliency when validated against real data
- Do NOT introduce or amplify bias compared to the original dataset or real-world data
- Include transparency mechanisms (e.g., digital watermarking, metadata recording) to distinguish synthetic data from real data
- Document the synthetic-data generation methodology and associated risk mitigation

**Verification**:
- Synthetic data representativeness is validated for the use case
- Accuracy/resiliency impact is validated against real data
- Bias is not introduced or amplified relative to source/real-world data
- Transparency mechanisms mark synthetic data as synthetic
- Generation methodology and risk mitigation are documented

---

## Rule RAI-23: Input-Data Handling for Prompting

**Rule**: Input data used when prompting AI systems MUST comply with confidentiality and integrity controls.

**Requirements**:
- If input involves confidential or sensitive data, only use authorized platforms/tools with appropriate technical controls
- Do NOT input data intended to manipulate AI systems into generating harmful, deceptive, or non-compliant content (e.g., prompts that infringe IP, produce unlawful content, or bypass usage restrictions)

**Verification**:
- Confidential/sensitive input is restricted to authorized platforms with technical controls
- Manipulative/abusive input intent is prevented and monitored
- Input-handling controls are documented for prompting workflows

---

## Rule RAI-24: Data Lifecycle Documentation and Lineage

**Rule**: Data-related documentation MUST be maintained throughout the AI Work Product lifecycle.

**Documentation Requirements**:
- Data used for development (training, validation, testing, fine-tuning): retention logs, traceability, data lineage, preprocessing steps, and assessments performed, plus all quality checks and remediation actions
- Data quality evaluations, risk-mitigation efforts, and methods for collection, selection, labeling, cleaning, and analysis
- Synthetic-data generation methodology and associated risk mitigation
- Operational metadata for performance monitoring and auditability
- Event logs documenting system actions, decisions, and modifications (with defined retention)
- An inventory of existing documentation, including underlying contracts and terms of use

**Verification**:
- Data lineage, retention logs, traceability, and preprocessing steps are documented
- Data quality evaluations and remediation actions are recorded
- Operational metadata and event logs exist with defined retention
- An inventory of data-related contracts/terms is maintained

---

## Rule RAI-25: AI Technical Documentation Dossier

**Rule**: High-risk AI Work Products MUST maintain a complete Technical Documentation dossier, approved by the RAI CoE, kept current throughout the lifecycle, and retained for at least 10 years after being placed on the market or put into service. Where a requirement is not applicable, the Accountable Executive MUST document a justification.

**Dossier Contents** (as applicable to the product):
- **Compliance statement** demonstrating adherence to AI Policy and Standards
- **General description**: intended purpose, developers/providers, date, version relative to prior versions; resources used across the lifecycle (internal/third-party data, tools, compute infrastructure, models, development platforms, deployment environments, foundation models, agentic platforms); all forms in which it is placed on the market (embedded, downloadable, API)
- **Interaction**: how the product interacts with other hardware/software/AI systems, including agent-to-agent/system interaction capabilities
- **User interface**: basic description of the UI provided to deployers
- **Software/hardware**: relevant software/firmware versions and update requirements; hardware the product runs on
- **Instructions of use** for the deployer
- **Elements and development**: development methods/steps; recourse to pretrained systems / Foundation-GPAI models / third-party tools/services and how they were used, integrated, fine-tuned, or modified (whether fine-tuning was performed, what data was used, whether testing was performed)
- **Design specification**: general logic, algorithms, data structures; key design choices with rationale and assumptions; intended persons/groups; main classifications; optimization targets and parameter relevance; expected output and output quality; trade-off decisions; foundation-model information and selection rationale; agentic architecture considerations (platforms/frameworks)
- **Architecture**: how software components build on / feed into each other and integrate into overall processing
- **Computational resources**: resources used to develop, train, test, and validate
- **Data requirements (datasheets)**: dataset general description, provenance, scope, main characteristics; how data was obtained/selected; labeling and data-cleaning methodologies
- **Changes**: pre-determined changes and their continuous-compliance solutions; relevant lifecycle changes made
- **Validation and testing**: procedures used; validation/testing data and characteristics; metrics for discriminatory impact, accuracy, robustness, fairness, and explainability; dated, signed test logs and reports
- **Cybersecurity measures** adopted (cross-reference the Security Baseline / Encryption extensions rather than duplicating)
- **Monitoring, functioning and controls**: capabilities and limitations, degrees of accuracy for specific groups and overall; foreseeable unintended outcomes and sources of risk to health/safety/fundamental-rights/discrimination; human oversight measures and interpretation aids for deployers; input-data specifications; for agentic platforms, the validation/testing methods, monitoring methods, human-oversight features, and controls available to agent developers/deployers
- **Appropriateness of performance metrics**: justification of metric appropriateness
- **Post-market monitoring**: the plan to evaluate performance in the post-market phase

**Lifecycle**:
- Approved by the RAI CoE and kept current during the product's lifecycle
- Retained for at least 10 years after market placement / service entry
- Non-applicable requirements carry a documented justification from the Accountable Executive

**Verification**:
- A Technical Documentation dossier exists covering all applicable items above
- Non-applicable items have a documented justification
- The dossier is RAI CoE-approved and kept current across the lifecycle
- Retention meets the 10-year minimum
- Cybersecurity and agentic-architecture items cross-reference the relevant extensions

---

## Rule RAI-26: Foundation Model Review, Inventory, and Ongoing Monitoring

**Rule**: Foundation Models (FMs) / General-Purpose AI Models that power an AI Work Product MUST be drawn from a reviewed-and-inventoried set, each carrying a documented risk-and-limitations summary, and MUST be monitored for updates that could change that risk profile.

**Inventory and Review**:
- Maintain an inventory of reviewed Foundation Models, prioritized by relevance/usage, established in collaboration with key stakeholders (e.g., RAI CoE nexus for SME analysis)
- Each reviewed FM MUST have an available summary of its risks and limitations to support responsible selection and use
- Before adopting an FM, the team MUST consult the reviewed-FM inventory and its risk/limitations summary; use of an un-reviewed FM requires escalation to the RAI CoE

**Ongoing Monitoring**:
- Monitor reviewed FMs for provider updates (new versions, capability/behavior changes, deprecations) and revise the risk-and-limitation analysis accordingly
- Correlate FM updates with the AI Work Product's quality/safety metrics (links to RAI-05)

**Verification**:
- The FM(s) used are present in the reviewed-FM inventory with a documented risk/limitations summary
- FM selection references the inventory; un-reviewed FMs are escalated and documented
- FM update monitoring is configured and the risk/limitation analysis is revised on change
- Foundation-model risk implications for the specific use case are documented (links to RAI-18)

---

## Rule RAI-27: Agentic AI Framework Risk Inventory

**Rule**: Third-party Agentic AI Frameworks (e.g., LangChain, LangGraph, AutoGen) used to build AI Agents MUST be selected from a reviewed set with a documented risk-and-limitations analysis, and that analysis MUST be maintained.

**Requirements**:
- Identify the key third-party Agentic AI Framework(s) in use and reference a published summary of their associated risks and limitations to guide responsible selection and implementation
- Because frameworks are developer-controlled and not centrally managed, the team MUST perform use-case-specific evaluation and implement tailored controls for the chosen framework's risks (links to RAI-18, AGENTIC-FW rules)
- Maintain the framework risk/limitation analysis and re-evaluate on framework version changes

**Verification**:
- The Agentic AI Framework(s) in use are documented with an associated risk/limitations analysis
- Framework-specific risks are evaluated for the use case and tailored controls are implemented
- The framework risk analysis is maintained and re-checked on version change

---

## Rule RAI-28: Agentic AI Platform Governance

**Rule**: Where an AI Work Product is built on or deployed through an Agentic AI Platform (Accenture-built, Avanade, or third-party deployed internally), the platform itself MUST be governed independently of the individual agent use cases.

**Accountability**:
- Each Agentic AI Platform MUST have an assigned Accountable Executive who validates compliance with these requirements, recorded in the AI compliance/governance register (e.g., Workbench for AI Compliance and Governance)

**Platform Feature and Capability Assessment**:
- The platform MUST provide, and the team MUST assess, features and capabilities that enable developers/deployers to mitigate AI Agent risks, covering at minimum:
  - **Explainability and safety**: transparency into how agent decisions are made, and mechanisms for users to intervene when errors occur
  - **Auditability and traceability**: features that support auditing and tracing agent behavior
  - **Monitoring**: capabilities to monitor and manage agent activities to support risk identification
  - **Accountability and human oversight**: human-machine interface tools that allow agents to be effectively overseen and controlled
  - **Testing and accuracy**: features enabling comprehensive testing and evaluation of agents, including multi-agent interactions
- Pre-built agents provided by the platform MUST be evaluated as part of risk management for their effectiveness in mitigating risk

**Platform Risk Management and Documentation**:
- Conduct an AI risk-management review of the platform (per RAI-17 / Standard #5) and confirm the platform's Residual Risk is acceptable in consultation with the RAI CoE
- Identify and disclose known platform limitations that can impact performance, reliability, or safety; consolidate risks across functions (e.g., Information Security, Data Privacy)
- Complete platform Technical Documentation (per RAI-25); where a section is not applicable, document a justification
- Provide developers using the platform with information sufficient for effective/safe use, understanding of operational boundaries/constraints/integration considerations, and mitigation of misuse/misinterpretation; the RAI CoE reviews/approves this documentation prior to deployment

**Verification**:
- A platform Accountable Executive is assigned and recorded in the governance register
- Platform features are assessed across explainability, auditability, monitoring, human oversight, and testing
- Pre-built agents are evaluated within risk management
- Platform residual risk is accepted and known limitations are disclosed
- Platform Technical Documentation is complete and RAI CoE-approved before deployment
- Developer-enablement information (safe use, operational boundaries, misuse mitigation) is provided and reviewed

---

## Rule RAI-29: AI Literacy and Competence

**Rule**: Individuals and teams that develop, deploy, or operate AI Work Products (including AI Agents) MUST have an adequate level of AI literacy proportional to the system's risk and deployment context.

**Requirements**:
- Ensure team members have the skills, knowledge, and understanding to fulfil their obligations, achieve informed deployment, and be aware of the opportunities, risks, and possible harms of the AI
- When staffing, account for technical knowledge, experience, education, and training relative to the AI Work Product's risk and the context/persons on whom it will be used
- Complete any required AI literacy/training before developing, deploying, or using the AI Work Product
- Heightened attention applies where low-code/no-code platforms allow less-trained personnel to build agents — verify competence before deployment
- Understand the risk of the individual agent prior to deployment, including risks in the applicable foundation model(s) and leveraged architecture

**Verification**:
- Team AI-literacy/competence is assessed relative to the system's risk and context
- Required training is identified and completed before development/deployment/use
- Competence checks are applied for low-code/no-code-built agents
- Individual-agent risk understanding (FM + architecture) is documented prior to deployment

---

## Rule RAI-30: Agent Appropriateness and Business-Value Alignment

**Rule**: AI Agents MUST be purpose-built, aligned with business objectives, and appropriate for their specific use case given the risks and limitations of the underlying platform/framework.

**Requirements**:
- Confirm the agent is purpose-built and capable of delivering measurable value in compliance with the AI Standards
- Assess appropriateness: whether the agent can execute the intended task reliably across the range of expected deployment conditions, accounting for trade-offs in risks and limitations of leveraging AI Agents
- Ensure the agent is appropriate for the use case accounting for the risk and limitations of the Agentic AI Platform or Framework
- Reassess appropriateness when the use case, domain, or deployment context changes

**Verification**:
- The agent's business objective and measurable value are documented
- An appropriateness assessment covers reliable execution across expected deployment conditions
- Platform/framework risks and limitations are accounted for in the appropriateness decision
- Appropriateness is reassessed on use-case/domain/context change

---

## Rule RAI-31: Agent-Specific Testing and Evaluation Metrics

**Rule**: AI Agents MUST be tested against defined metrics and thresholds appropriate to their intended purpose before deployment, using agent-appropriate evaluation techniques (this complements, and does not replace, adversarial testing under RAI-08).

**Evaluation Techniques** (select those appropriate to the use case):
- **End-to-end task completion**: the agent's ability to achieve defined goals through a series of actions
- **Step-level accuracy**: correctness of individual actions within a larger workflow (critical for multi-step processes)
- **Precision and recall**: accuracy in information retrieval and completeness of captured detail (e.g., summarization, complex queries)
- **Contextual understanding**: proficiency in maintaining and using context across interactions
- **Task-specific accuracy**: accuracy in task performance such as classification or retrieval

**Requirements**:
- Define metrics and thresholds appropriate to the intended purpose prior to placing on the market / putting into service
- Account for testing challenges unique to agents, including orchestration and the difficulty of enumerating all subtasks or verifying reliable task linking
- Document test logs and metrics (links to RAI-25 dossier)

**Verification**:
- Agent evaluation metrics and thresholds are defined and tied to intended purpose
- End-to-end and step-level performance are evaluated for multi-step agents
- Orchestration/subtask testing challenges are addressed
- Test logs and metrics are documented before deployment

---

## Rule RAI-32: Multi-Agent System Holistic Evaluation

**Rule**: When AI Agents are integrated into a multi-agent ecosystem to achieve a use case, the system MUST be evaluated and governed as a whole, not only as individual agents.

**Requirements**:
- Evaluate the collective performance and interaction of collaborating agents (e.g., specialized agents coordinated by an orchestration agent) against the use case
- Assess emergent, cross-agent risks (failure cascades, amplification of foundation-model risks across the architecture, unexpected interaction effects)
- Apply the risk screening, testing, and residual-risk determination at the multi-agent-system level

**Verification**:
- Multi-agent systems have a holistic evaluation of collective performance and interactions
- Cross-agent/emergent risks (cascades, amplification) are assessed
- Risk screening and residual-risk determination are performed at the system level

---

## Rule RAI-33: AI Decommissioning, Retirement, and Deactivation

**Rule**: AI Work Products MUST have protocols for safe deactivation and responsible decommissioning across the lifecycle; this extends beyond the emergency kill-switch (RAI-09) to planned retirement.

**Deactivation**:
- Establish protocols to deactivate the AI Work Product when necessary, and maintain communication plans to inform AI stakeholders when it is deactivated

**Decommissioning and Retirement**:
- Review and assess the decommissioning of resources allocated to the AI Work Product
- Undertake measures to ensure continued performance and compliance after allocated resources are decommissioned, including proper handling of associated data and coordination with the RAI CoE to maintain business continuity and legal/regulatory compliance
- Undertake appropriate risk-management measures so decommissioning and phasing out is done safely and responsibly; the RAI CoE supports and reviews decommissioning/phase-out risks and advises on measures

**Verification**:
- Deactivation protocols and stakeholder communication plans exist
- Resource decommissioning is reviewed and assessed
- Post-decommissioning performance, compliance, and data handling are ensured with continuity/regulatory coordination
- Decommissioning/phase-out risks are managed with RAI CoE support

---

## Rule RAI-34: Technical and Functional Resource Risk Management

**Rule**: The risks arising from the technical and functional resources used across the AI Work Product lifecycle MUST be identified, evaluated proportional to their potential impact, mitigated, and monitored for change.

**In-Scope Resources**:
- Internal and third-party data, tools, computing infrastructure, models, development platforms, and deployment environments

**Requirements**:
- Account for resource-driven risks in risk identification, including third-party AI software/data and other AI supply-chain issues, and the potential for misuse
- Ensure the vendor providing resources makes available the information needed to understand the resource's risk (limitations, functionality, RAI alignment, technical documentation); where unavailable, the vendor must provide a justification
- Ensure the risks and limitations of resources are properly mitigated as part of the risk-management measures; evaluation extent is proportional to potential impact
- Monitor changes in the risk profile of key resources (updates, version changes) and take action to mitigate any new risk or non-compliance (links to RAI-05, RAI-11)

**Verification**:
- Resource-driven risks (data, tools, infra, models, platforms, environments) are identified proportional to impact
- Vendor resource-risk information is obtained or a justification is recorded
- Resource risks/limitations are mitigated within risk-management measures
- Resource risk-profile changes are monitored and acted upon

---

## Rule RAI-35: Third-Party AI Work Product Usage and Instructions-of-Use Adherence

**Rule**: Third-party AI Work Products (Foundation/GPAI models, Generative AI, Agentic AI Platforms, and AI Agents) MUST be used strictly according to the vendor's instructions of use, related documentation, and intended purpose.

**Requirements**:
- Use third-party AI per the instructions of use, technical documentation, intended purpose, and defined risk-management measures
- Ensure access to, and retention of, the vendor's instructions of use and technical documentation (including, where relevant, information about the model's training/testing process and evaluation results)
- Use third-party AI only under valid contract/license terms as approved by procurement, with applicable third-party controls implemented
- Inform the RAI CoE of any case in which use of the third-party product may result in adverse risks to health/safety, consumers, the environment, public security, or other public interests

**Verification**:
- Third-party AI is operated per instructions of use and intended purpose
- Instructions of use and technical documentation are accessible and retained
- Contract/license terms and third-party controls are verified before use
- Adverse-risk cases are escalated to the RAI CoE

---

## Rule RAI-36: Platform Monitoring Continuity and Failover

**Rule**: Agentic AI Platform monitoring and continuity controls MUST be proportional to the number of AI Agents deployed and their business impact, and MUST provide failover and fallback mechanisms to prevent disruption of critical operations during platform failures.

**Requirements**:
- Scale monitoring and continuity controls to the count of deployed agents and their business criticality
- Provide failover/fallback mechanisms that preserve critical operations during platform failures (coordinate with the Resiliency Baseline extension rather than duplicating resilience mechanics)
- Ensure post-market monitoring accounts for challenges such as high-frequency, real-time decisions taken by agents

**Verification**:
- Monitoring/continuity controls are proportional to deployed-agent count and business impact
- Failover/fallback mechanisms exist to prevent disruption during platform failures
- High-frequency/real-time decision monitoring challenges are addressed

---

## Rule RAI-37: Non-AI Alternatives and Control-Failure Consideration

**Rule**: When selecting risk-management measures for a high-risk AI Work Product, viable non-AI alternatives and the operational effectiveness of controls (including control failures) MUST be considered.

**Requirements**:
- Consider viable non-AI alternative systems, approaches, or methods that could reduce the magnitude or likelihood of the identified risk
- Consider the operational effectiveness of the identified control measures, explicitly including scenarios where a control fails
- Consider the resources required to manage the high-risk AI Work Product's risks in this trade-off

**Verification**:
- Non-AI alternatives are evaluated as part of risk-management measure selection
- Control operational effectiveness, including control-failure scenarios, is assessed
- The resource cost of managing risk is weighed against alternatives

---

## Rule RAI-38: Governance Roles, Review Gates, and RACI

**Rule**: Beyond the AI System Owner (RAI-04) and Accountable Executive / value-chain roles (RAI-15), the AI Work Product MUST have the applicable governance roles and review/approval gates identified and engaged.

**Roles and Engagement Points**:
- **RAI CoE**: supports and validates risk management, examines/approves technical documentation before deployment, reviews the post-market monitoring plan, reviews known/foreseeable risks, and reassesses high-risk products on new region/industry/use-case and at least annually
- **Legal AI and Data Team**: engaged for Generative AI / Foundation-Model questions and for uses not pre-approved with guardrails
- **Responsible AI HR CoE**: engaged (and its approval obtained) for AI Work Products used in connection with HR
- **Data science experts / lead data scientist**: assist AI determination and Responsible AI by Design
- **Development team**: responsible for design/development compliance and Responsible AI by Design
- **Asset/Tool Owner**: confirms data collection lawfulness and that usage rights permit the intended use case
- **Contract Management / Buyside Contracting**: ensures vendor agreements specify the information, documentation, capabilities, and technical access needed for compliance
- **Geographic Compliance & Corporate (GCC) / local legal counsel**: advises on applicable local laws and regulations
- Accountability transfer: on any change impacting accountability, responsibilities MUST be formally transferred to another Accountable Executive

**Review Gates**:
- High-risk technical documentation MUST be RAI CoE-approved before deployment
- The risk-management process outcomes MUST be documented in the AI Risk Management Report by the RAI CoE

**Verification**:
- Applicable governance roles are identified and engaged with documented responsibilities
- RAI CoE review/approval gates (technical documentation, post-market plan, residual risk) are evidenced
- HR use cases are routed to the RAI HR CoE; GenAI/FM questions to the Legal AI and Data Team
- Vendor-agreement obligations (info, documentation, technical access) are addressed by Contract Management
- Accountability transfer is performed on changes impacting accountability

---

## Rule RAI-39: Category-Specific Transparency Obligations

**Rule**: In addition to general AI disclosure (RAI-02), AI Work Products falling within specific categories MUST implement the corresponding end-user disclosure or content-marking obligations.

**Category Obligations**:
- **Direct interaction with natural persons**: disclose that the user is interacting with an AI system
- **Emotion recognition / biometric categorization**: disclose that the system recognizes emotion or performs biometric categorization (note: several of these practices also require prohibited-practice screening under RAI-16)
- **Deep fakes**: content that constitutes an image/audio/video deep fake MUST be marked/disclosed as artificially generated or manipulated
- **Synthetic and public-interest content**: AI-generated or manipulated text published to inform the public on matters of public interest, and synthetic audio/image/video/text content, MUST be identifiable as AI-generated/manipulated

**Requirements**:
- Determine which categories apply and implement sufficient disclosure methods for the end-user for each applicable category
- Disclosure/marking MUST be machine- and human-detectable where feasible (e.g., labels, watermarks, metadata; links to RAI-22 synthetic-data marking)

**Verification**:
- Applicable transparency categories are identified for the AI Work Product
- Category-specific disclosure/marking is implemented for each applicable category
- Deep-fake and synthetic/public-interest content is marked as AI-generated/manipulated
- Emotion-recognition/biometric-categorization disclosures are present where applicable

---

## Stage Applicability Matrix

| RAI Rule | Requirements | App Design | Functional Design | NFR Design | Code Gen | Code Review | Build & Test |
|----------|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| RAI-01 (Fairness & Bias) | ✓ | ✓ | N/A | ✓ | N/A | ✓ | ✓ |
| RAI-02 (Transparency) | ✓ | ✓ | ✓ | N/A | ✓ | ✓ | N/A |
| RAI-03 (Content Safety) | N/A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| RAI-04 (Accountability) | ✓ | ✓ | N/A | N/A | N/A | N/A | N/A |
| RAI-05 (Drift Monitoring) | N/A | ✓ | N/A | ✓ | ✓ | N/A | ✓ |
| RAI-06 (Data Quality) | N/A | ✓ | ✓ | N/A | ✓ | ✓ | ✓ |
| RAI-07 (User Consent) | ✓ | ✓ | ✓ | N/A | ✓ | ✓ | N/A |
| RAI-08 (Adversarial Testing) | N/A | N/A | N/A | ✓ | N/A | N/A | ✓ |
| RAI-09 (Safety Boundaries) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| RAI-10 (IP Protection) | N/A | N/A | N/A | N/A | ✓ | ✓ | N/A |
| RAI-11 (Sustainability) | N/A | ✓ | N/A | ✓ | ✓ | N/A | N/A |
| RAI-12 (Regulatory) | ✓ | ✓ | N/A | ✓ | N/A | N/A | ✓ |
| RAI-13 (Human by Design) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| RAI-14 (AI Determination & Registration) | ✓ | ✓ | N/A | N/A | N/A | N/A | N/A |
| RAI-15 (Accountable Exec & Roles) | ✓ | ✓ | N/A | N/A | N/A | N/A | N/A |
| RAI-16 (Prohibited-Practice Screening) | ✓ | ✓ | N/A | N/A | N/A | N/A | N/A |
| RAI-17 (RAI Assessment & Residual Risk) | ✓ | ✓ | N/A | ✓ | N/A | N/A | ✓ |
| RAI-18 (GenAI & Foundation-Model Gov) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | N/A |
| RAI-19 (Data Sourcing & Provenance) | ✓ | ✓ | ✓ | N/A | ✓ | ✓ | N/A |
| RAI-20 (Client / Client-Derived Data) | ✓ | ✓ | ✓ | N/A | ✓ | ✓ | N/A |
| RAI-21 (Training/Fine-Tuning Data Quality) | ✓ | ✓ | ✓ | N/A | ✓ | ✓ | ✓ |
| RAI-22 (Synthetic Data Governance) | N/A | ✓ | ✓ | N/A | ✓ | ✓ | ✓ |
| RAI-23 (Input-Data Handling) | N/A | ✓ | ✓ | ✓ | ✓ | ✓ | N/A |
| RAI-24 (Data Lifecycle Documentation) | ✓ | ✓ | ✓ | N/A | ✓ | N/A | ✓ |
| RAI-25 (Technical Documentation Dossier) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| RAI-26 (Foundation Model Review & Inventory) | ✓ | ✓ | N/A | ✓ | ✓ | ✓ | ✓ |
| RAI-27 (Agentic Framework Risk Inventory) | ✓ | ✓ | N/A | ✓ | ✓ | ✓ | N/A |
| RAI-28 (Agentic AI Platform Governance) | ✓ | ✓ | N/A | ✓ | N/A | ✓ | ✓ |
| RAI-29 (AI Literacy & Competence) | ✓ | ✓ | N/A | N/A | N/A | N/A | N/A |
| RAI-30 (Agent Appropriateness & Value) | ✓ | ✓ | ✓ | N/A | N/A | ✓ | ✓ |
| RAI-31 (Agent Testing & Eval Metrics) | N/A | ✓ | ✓ | ✓ | N/A | N/A | ✓ |
| RAI-32 (Multi-Agent Holistic Evaluation) | ✓ | ✓ | N/A | ✓ | N/A | N/A | ✓ |
| RAI-33 (Decommissioning & Retirement) | ✓ | ✓ | N/A | ✓ | ✓ | N/A | ✓ |
| RAI-34 (Resource Risk Management) | ✓ | ✓ | N/A | ✓ | ✓ | ✓ | ✓ |
| RAI-35 (Third-Party Usage & Instructions) | ✓ | ✓ | ✓ | N/A | ✓ | ✓ | N/A |
| RAI-36 (Platform Monitoring Continuity) | N/A | ✓ | N/A | ✓ | ✓ | N/A | ✓ |
| RAI-37 (Non-AI Alternatives & Control Failure) | ✓ | ✓ | N/A | ✓ | N/A | N/A | N/A |
| RAI-38 (Governance Roles & Review Gates) | ✓ | ✓ | N/A | N/A | N/A | ✓ | ✓ |
| RAI-39 (Category-Specific Transparency) | ✓ | ✓ | ✓ | N/A | ✓ | ✓ | ✓ |
