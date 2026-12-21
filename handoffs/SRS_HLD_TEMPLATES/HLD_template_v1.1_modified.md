# [Revised] HLD Template
Version: 2026-03-21
Version Label: HLD Template v1.1-modified

## 1. Background

### 1.1 Purpose
- Prerequisites: 본 HLD를 이해하기 위해 도움이 될 수 있는 사전지식(관련 기술 표준, 용어 정의, 베이스라인 시스템 구조 등)을 기재함

### 1.2 Scope
- In Scope: 설계에 포함되는 상위 구조, 주요 모듈의 책임, 외부 인터페이스 및 대표 시나리오를 기술함
- Out of Scope: 본 설계 범위에 포함되지 않는 항목을 기술함

## 2. General Description

### 2.1 Overview
#### 2.1.1 Purpose & Role
- 설계 대상으로 하는 SW의 정의와 목적을 기술함
- 기존 SW를 개선하는 경우 구체적인 개선 포인트를 명시함

### 2.2 Assumptions and Constraints
- HW Dependencies: HW 의존사항을 기술하며, 특정 HW 블록이 존재하는 경우에만 SW가 올바르게 동작하는 경우를 기재함
- Constraints: 특정 조건이나 환경에 따라 기능이 제한되거나 동작 가능 여부가 달라지는 경우를 기술함
- General Assumptions: 설계 시 아직 확인하지 못한 부분이나 특정 조건을 가정하고 있는 경우 해당 사항을 기술함

## 3. Architecture

### 3.1 Refinement of Non-functional Requirements
- 아키텍처에 영향을 주는 비기능 요구사항을 기술함
- Requirement는 `NFR#` 형식으로 관리함 (예: NFR#1, NFR#2)
- 권장 정리 형식은 아래 표를 따름
  - NFR ID
  - Non-functional Requirement Name
  - Description
  - Associated Design Rationale
- Associated Design Rationale은 아래 세 가지 관점만 사용함
  - Maintainability
  - Efficiency
  - Reliability

### 3.2 Design Rationale
- 3.1에서 정의한 Associated Design Rationale 관점 기준으로 정리함
- 아래 형식을 권장함
  - Design Rationale #1: Maintainability
  - Design Rationale #2: Efficiency
  - Design Rationale #3: Reliability
- 각 절에는 해당 관점에서 왜 현재 아키텍처가 적절한지 근거를 기술함

### 3.3 Architecture Description
- 전체 SW 아키텍처를 기술하며, 뒤에 이어지는 Architecture Candidate / Evaluation에서 이루어진 결정을 기반으로 작성함

#### 3.3.1 Structural / Module View
- SW를 구성하는 Module과 그들 간의 관계를 구조적 관점에서 표현함
- Block Diagram, Class Diagram 등의 활용을 권장함

#### 3.3.2 Behavior View (Optional)
- 모듈들이 실행 중에 상호작용하는 패턴이나 순서를 개괄적으로 기술함
- Communication Diagram, State Diagram 등의 활용을 권장함

### 3.4 Architecture Candidate (Optional)
- 설계 대안별 Associated Design Rationale / Description / Core Modules / Reference Architectural Pattern을 기술함

### 3.5 Architecture Evaluation (Optional)
- 후보군별 Summary / Pros / Cons / Design Rationale / Evaluation (Accept/Reject)을 기술함

## 4. Operation Scenarios

### 4.1 Functional Scenarios Overview
- 3.3.1 Structural / Module View에 정의된 Module을 기준으로, 각 Functional Requirement에 해당하는 동작 Scenario를 기술함

### 4.2 Refinement of Functional Requirements
- 하나의 Functional Requirement Name에 대해 ID를 부여하고, 개별 ID별 Functional Requirement Name과 Associated Scenarios를 기술함

### 4.3 Scenario #1 &lt;Name&gt;
- 4.2에서 매핑된 개별 시나리오의 상세 동작 흐름을 기술함
- 3.3.1의 모듈 간 Interaction을 중심으로 Sequence Diagram, MSC 등을 포함할 수 있음

## 5. Design Descriptions (Optional)

- Structural / Module View에 정의된 Module 중, 내부 구조 또는 동작, 이전 버전 대비 변경사항 등에 대해 추가 설명이 필요한 경우 기술함
- Interface, Data Structure, Rule / Policy / State, Verification 관련 설명도 필요 시 각 Module 설명 내에서 함께 기술함

### Module #1: &lt;Name&gt;

#### 5.x.1 Overview / Changes
- Module의 목적, 역할, 책임, 대략적인 작동 방법을 기술함
- 필요한 경우 이전 버전 대비 변경사항을 함께 기술함
- 본 Module이 담당하는 책임과 담당하지 않는 책임의 경계를 함께 명시할 수 있음

#### 5.x.2 Structure
- Module의 내부 구조를 설명함
- Block Diagram, Class Diagram 활용을 권장함

#### 5.x.3 Procedure / Behavior
- Module 내부에서의 Communication, Function Call 순서, 동작 흐름을 표현함
- Sequence Diagram, MSC(PlantUML), State Flow 등의 활용을 권장함

#### 5.x.4 Interface
- Module의 외부 Interface, Public API, Input / Output interaction point를 기술함

#### 5.x.5 Data Structure
- Module의 Interface에서 사용하는 Custom 자료구조(구조체), Enum, Context, Snapshot, Decision Model 등을 기술함

#### 5.x.6 Rule / Policy / State
- 필요 시 상태 정의, 우선순위, Conflict Rule, Block Condition, Fallback Condition, Policy Rule 등을 기술함

#### 5.x.7 Constraints / Notes
- 해당 Module에만 적용되는 제약사항, Assumption, Thread / Call context, Ownership 등을 기술함

#### 5.x.8 Verification Point
- 해당 Module에서 확인해야 할 핵심 검증 포인트를 기술함
- Unit Test 관점, Integration Check 관점, 주요 Fail-safe / Boundary Case 등을 포함할 수 있음
