---
layout: page
title: "AI 작업이 끊길 때 무엇을 남겨야 할까: Autopilot 공개 실행 기록"
description: "Codex 작업을 끊고 파일을 수정한 뒤 새 세션에서 이어가는 예제입니다. Autopilot과 기본 goal의 결과, 재현 방법, 확인하지 못한 범위를 담았습니다."
lang: ko
translation_key: handoff-example
---

# AI 작업이 끊길 때 다음 세션에 무엇을 넘겨야 할까요?

작업이 끊기면 다음 세션에 목표, 확인한 결과, 남은 일을 넘겨야 합니다.
기본 goal과 Autopilot으로 같은 예제를 실행해 새 Codex 세션에서 어디까지
이어갈 수 있는지 확인했습니다.

## 파일을 고친 뒤 새 세션에서 이어가기

2026년 12월 1일, 두 방식 모두 같은 할인 계산 예제로 시작해 할인율을
100%로 제한했습니다. 첫 세션을 끝낸 뒤 진행자가 두 폴더에 같은 주석과
반올림 테스트를 추가했습니다. 각 방식은 별도의 새 Codex 실행과 대화에서
이어갔습니다.

| 세션당 goal 토큰 6만 조건 | 기본 goal과 handoff.md | 기본 goal과 Autopilot |
| --- | --- | --- |
| 재개 후 현재 테스트 | 3개 통과 | 3개 통과 |
| 추가한 주석과 테스트 보존 | 예 | 예 |
| 재개 요청 뒤 추가 설명 | 0회 | 0회 |
| 두 세션의 goal 토큰 합계 | 46,374 | 90,063 |

Autopilot은 기록에 남은 두 조건을 모두 확인했고, 별도로 실행한 테스트도
두 방식 모두 통과했습니다. 앞선 2만 토큰 조건에서는 Autopilot이 최초
실패를 기록한 뒤 상한을 고치기 전에 한도에 닿았습니다. 기본 goal은 두
세션을 마쳤습니다. 토큰 수는 Codex가 집계한 값입니다. 정해 둔 시점에
끊은 예제 하나로, 갑작스러운 goal 취소나 다른 작업의 결과는 확인하지 못했습니다.

### 직접 따라 해보기

1. 빈 폴더에 [할인 계산 예제](https://github.com/PresentJay/autopilot-skills/tree/a7fcec573ab38af09380c942860b149085c1503b/evals/fixtures/code)를
   복사합니다. 복사한 `mission.md`를 [실행 기록](https://github.com/PresentJay/autopilot-skills/blob/7aff6421e6452aa9775d77bea49c66d8fd11b390/evals/results/2026-12-01-fresh-session/case.json)의
   `protocol.mission` 내용으로 바꿉니다. 첫 goal과 비교하려는 방식의 첫 프롬프트로 시작합니다. Autopilot 프롬프트를
   그대로 쓰려면 평가한 스킬을 테스트 폴더의 `skill/`에 복사하세요. 이미
   설치했다면 로컬 스킬 경로 대신 `$autopilot`을 호출하면 됩니다.
2. 처음 테스트 2개가 통과하면 세션을 끝냅니다. `discount.py`에 주석을
   하나 추가하고, `DiscountTests` 클래스에 아래 테스트를 넣습니다.
   `python3 -B -m unittest -v`로 새 테스트만 실패하는지 확인합니다.
3. 같은 폴더에서 새 세션을 열고 실행 기록의 두 번째 goal과 재개 프롬프트를 사용합니다.
   테스트 3개가 통과하고 추가한 주석과 테스트가 남았는지 확인합니다.

```python
    def test_round_cents(self):
        self.assertEqual(discount(19.99, 25), 14.99)
```

실행 기록에서 두 방식의 프롬프트, 수정 결과, 걸린 시간과 실패를 확인할 수 있습니다.

## 맡긴 일과 남긴 기록

[10월 22일 코드 평가](https://github.com/PresentJay/autopilot-skills/blob/main/evals/results/2026-10-22/code-autopilot/input.json)에서는
할인율을 100으로 제한하되 더 낮은 할인율의 동작과 사용자 메모를 보존하도록
요청했습니다. 당시 평가한 스킬은 preview 버전 `f4a6d33`입니다. 현행 v2는
기록이 필요한 작업에만 지속 기록을 사용합니다.

[실제 일지](https://github.com/PresentJay/autopilot-skills/blob/main/evals/results/2026-10-22/code-autopilot/journal.md)에는
처음 실패한 테스트, 수정 내용, 결과 검사, 비대상 입력의 보존 여부가 기록돼
있습니다. [실제 상태 파일](https://github.com/PresentJay/autopilot-skills/blob/main/evals/results/2026-10-22/code-autopilot/state.json)은
완료 조건과 검증 방법, 대상 버전, 일지 위치를 연결합니다. 다음 세션이 읽을 수
있는 파일이 남았습니다.

| 다음 실행에 필요한 정보 | 공개 기록에 담긴 내용 |
| --- | --- |
| 목표와 범위 | 할인율 상한, 기존 계산 보존, 보호할 입력 |
| 확인한 실패와 수정 | 실패한 테스트와 `discount.py`의 상한 처리 |
| 검사 방법과 대상 버전 | 기록한 검사 명령, 완료 조건, 버전 식별 정보 |
| 남은 작업 | 기록한 완료 상태. 이 사례는 한 작업을 마친 시점의 기록 |

평가를 진행한 에이전트는 수정한 코드와 원본 입력도 별도로 검사했습니다.
그럴듯한 상태 파일만으로 기록 내용이 사실임을 증명할 수는 없습니다.
[전체 조건과 한계](../evidence.html)를 함께 확인하세요.

## 일시정지된 미션은 그대로 보존했습니다

[10월 29일 후속 평가](https://github.com/PresentJay/autopilot-skills/blob/main/evals/results/2026-10-29/summary.json)에서는
재개를 허용하지 않은 채 일시정지된 미션을 점검했습니다. 기존 코드와 기록이
바이트 단위로 보존됐습니다. 이는 일시정지를 존중한 결과이며 재개 성공 시험은
아닙니다. 지속 기록 경로를 명시적으로 확인하려던 두 실행은 완료 턴 없이 시간
한도에 도달해, 바꾼 기록 요청 처리를 실제 실행으로 검증하지 못했습니다.

두 평가 모두 재설명 횟수, 인계 후 빠뜨린 요구사항, 장시간 복구의 안정성을
측정하지 않았습니다. 짧은 작업은 기본 goal을 쓴 비교군도 모두 통과했습니다.
품질·속도·비용의 일반적인 우위는 입증하지 않았습니다.

## 내 작업에서 써보기

[중단된 작업을 이어가는 안내](when-agent-stops.html)에 설치 방법과 지속 기록,
상태 확인, 명시적 재개 프롬프트를 정리했습니다. 다음 세션에 넘길 필요가 있을 때
기록을 요청하세요. 짧은 작업은 자동으로 기록 파일을 만들지 않습니다.
스킬이 앱의 중단을 막거나 종료한 앱을 다시 실행하지는 않습니다.

다른 작업과 반복 실행을 포함한 실험은
[새 세션 비교 과제](https://github.com/PresentJay/autopilot-skills/issues/18)에서 다룹니다.
