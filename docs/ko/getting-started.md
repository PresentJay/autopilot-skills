---
layout: page
title: "시작하기"
description: "Codex·Claude Code에 Autopilot을 설치하고 작업을 요청하는 방법, 미션 기록이 필요한 경우를 설명합니다."
lang: ko
translation_key: getting-started
---

# 새 대화에서 내 작업 이어 보기

Node.js 22.20 이상에서 둘 중 하나만 실행하고 에이전트를 선택하세요. 프로젝트용 명령은 사용할 폴더에서 실행합니다.

**모든 프로젝트에서 사용 · 개인용 추천**

```sh
npx skills add PresentJay/autopilot-skills --skill autopilot -g
```

**이 프로젝트에서만 사용**

```sh
npx skills add PresentJay/autopilot-skills --skill autopilot
```

## 작업을 저장하고 이어가기

새 대화에서 Codex는 `$autopilot version`, Claude Code는 `/autopilot version`으로 2.2.0인지 확인하세요. 터미널에서 `python3 --version`도 확인하세요.

스킬을 사용할 수 있는 빈 폴더를 열고 평소처럼 먼저 일을 맡기세요.

```text
packing.md에 여권을 적어 줘. 나중에 재개하면 내가 쓴 내용을 유지하고 충전기를 추가해 줘. 지금은 여권까지만 적고 멈춰.
```

**Codex**

```text
$autopilot save
```

**Claude Code**

```text
/autopilot save
```

같은 대화에서 저장하세요. 저장이 끝나면 `packing.md`에 직접 `이어폰`을 추가하고 **같은 폴더에서 새 대화**를 열어 재개하세요.

**Codex**

```text
$autopilot resume
```

**Claude Code**

```text
/autopilot resume
```

여권, 이어폰, 충전기가 모두 남았는지 확인하세요. 재개할 때는 지난 결과와 달라진 점, 다음 행동을 알려줍니다.

인계 기록은 `.autopilot.log/`에 보관합니다. Git이 이 폴더를 무시하지 않으면 커밋하기 전에 로컬 제외 방법을 확인하세요. 기록을 찾지 못하면 처음 저장한 폴더를 여세요.

한 작업을 끝낸 뒤 같은 폴더에서 다음 작업도 저장할 수 있습니다. 완료 기록은 보관하고 새 작업은 따로 저장합니다.

내 작업에서 써봤다면 [무엇을 이어갔고 어디에서 막혔는지 알려주세요](https://github.com/PresentJay/autopilot-skills/issues/new?template=showcase.yml). 공개해도 되는 내용만 남겨주세요.

## 작업 기록은 언제 남기나요?

이번 실행에서 끝낼 수 있는 작업은 스킬 본문만 읽고 결과를 확인합니다. 상태·일지 파일이나 전체 작업 폴더의 해시 목록은 만들지 않습니다. 다음 세션으로 넘길 작업, 반복 모니터링, 명시적으로 기록을 요청한 작업, 기존 미션에만 지속 기록을 사용합니다. 기존 일시정지 상태와 사용자 수정은 항상 보존합니다.

일반 미션은 완료 확인, 장애, 일시정지, 사용자·호스트의 실행 한도에 도달할 때까지 이어갑니다. 체크포인트에 도달했다는 이유만으로 멈추지 않습니다. `run-once`는 한 체크포인트로 제한합니다. 턴을 넘어 계속 실행하려면 호스트가 제공하는 native goal 사용을 명시적으로 요청하세요. 예약 실행은 별도 기능입니다.

명확한 일회성 작업에는 기본 goal만으로 충분할 수 있습니다. Autopilot은 재사용할 미션 정의와 작업 기록을 더합니다. 속도나 결과의 우위는 입증되지 않았습니다. [비교 결과와 한계](../evidence.html)를 확인하세요.
