# Feature Specification: GitHub Profile README Redesign

**Feature Branch**: `001-profile-readme-redesign`

**Created**: 2026-12-28

**Status**: Approved

**Input**: Full redesign of the profile README for software engineering recruiters: warm,
professional, with touches of Pokémon.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Recruiter skim (Priority: P1)

A recruiter opens the profile and learns quickly who Juan is, where Juan is headed and what
Juan's best work is.

**Why this priority**: It is the main reason the page exists.

**Independent Test**: A new reader looks for 30 seconds, then states the role and top project.

**Acceptance Scenarios**:

1. **Given** the profile page, **When** the first screen is read, **Then** the reader sees the
   name and the Software Engineer (TDP) role at Capital One, New York, starting February 2027.
2. **Given** the page, **When** the reader scrolls once, **Then** the toolkit and public projects
   come before the internship.

### User Story 2 - A person, not a resume (Priority: P2)

A visitor gets a sense of personality: interests, languages and Pokémon.

**Why this priority**: It makes the profile memorable.

**Independent Test**: A reader can name two personal facts after reading.

**Acceptance Scenarios**:

1. **Given** the page, **When** read, **Then** it mentions Real Madrid, the NBA, building new
   things and native English and Spanish.
2. **Given** a reader who does not know Pokémon, **When** read, **Then** no information is lost.

### User Story 3 - Dig deeper (Priority: P3)

An interested reader checks skills and projects, then gets in touch.

**Why this priority**: It supports follow-up once interest exists.

**Independent Test**: Every link opens its intended destination.

**Acceptance Scenarios**:

1. **Given** the page, **When** the reader wants to connect, **Then** LinkedIn and the blog are
   one click away.

### Edge Cases

- A third-party image or widget fails to load: all information remains readable.
- Narrow phone screen or dark mode: nothing is cut off or invisible.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The page MUST open with name, incoming role, location and start month.
- **FR-002**: The Capital One internship MUST be a brief, high-level summary with no internal
  architecture, scale or financial figures.
- **FR-003**: The toolkit and public projects MUST be the focus, showing architecture and
  decisions that can be verified in public code.
- **FR-004**: The page MUST state that the AWS Certified Cloud Practitioner is in progress.
- **FR-005**: The page MUST keep CompTIA Security+ (with its verification link) and the CTF win.
- **FR-006**: The page MUST include interests (technology, Real Madrid and soccer, NBA, creating
  and creative problem solving) and native English and Spanish.
- **FR-007**: Pokémon touches MUST draw on Gengar, the fifth generation and Treecko.
- **FR-008**: The page MUST NOT present Juan as seeking a job.
- **FR-009**: The skills list MUST be shorter to scan than the current one and contain only
  skills already claimed.
- **FR-010**: The page MUST link to LinkedIn and the blog, and drop the generic writing section.
- **FR-011**: The page MUST describe the Master's in Cybersecurity at FIU as in progress,
  finishing spring 2027.

- **FR-012**: The page MUST look like an original dashboard of cards with Pokémon touches. Headings MUST use plain professional language, not video game terms.

- **FR-013**: Cards MUST vary in size and position. The palette MUST be black and blue, with
  teal only for highlights.

- **FR-014**: Project cards MUST have subtle animation that hides no information and stops for
  visitors who prefer reduced motion.

## Success Criteria *(mandatory)*

- **SC-001**: In a 30-second read, a new reader can state the incoming role and top project.
- **SC-002**: 100% of claims trace to the owner or the previous README.
- **SC-003**: 100% of links work.
- **SC-004**: The page is fully readable on desktop and phone, in light and dark mode.
- **SC-005**: Nothing is committed to or pushed to the public repository until the owner approves
  the preview.

## Assumptions

- Only the README changes; repositories, pins and account settings are out of scope.
- "This February" means February 2027.
- The AWS IAM Dashboard is described without an end date.
