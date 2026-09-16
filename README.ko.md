<img src="assets/banner.png" alt="초록색 노트북과 말풍선이 있는 귀여운 리눅스 펭귄" width="100%">

# LINE Linux

[日本語](README.md) · **한국어** · [简体中文](README.zh.md) · [Español](README.es.md) · [English](README.en.md)

전용 Wine 환경과 애플리케이션 메뉴 바로가기를 사용해 Linux에 공식 Windows용 LINE을 설치합니다. 도우미와 문서는 일본어, 한국어, 중국어 간체, 스페인어, 영어를 지원합니다.

**독립적인 비공식 프로젝트입니다.** 앱은 LINE 공식 서버에서 다운로드합니다. LINE 안에서 자신의 계정으로 로그인하세요. 앱 UI 언어는 공식 LINE 설정으로 관리됩니다.

## 설치

필요 환경: **x86_64 Linux, Wine 11 이상, X11 또는 XWayland**. Ubuntu/Debian에서는 먼저 [WineHQ 안내](https://gitlab.winehq.org/wine/wine/-/wikis/Debian-Ubuntu)에 따라 Wine 11 이상을 설치하세요.

```bash
git clone https://github.com/Hybirdss/line-linux.git
cd line-linux
./line-linux --lang ko install
```

`sudo` 없이 실행하세요. 도우미는 누락된 시스템 패키지를 설치하기 전에 확인합니다. 초기 설정은 Microsoft에서 호환성 파일을 직접 다운로드하고 작은 로컬 도우미를 빌드합니다. 설정 후 애플리케이션 메뉴에서 **LINE Linux**를 열고 전화번호 또는 QR 인증을 완료하세요.

터미널 명령을 사용할 수 없으면 `~/.local/bin/line-linux`를 사용하세요.

## 일상적인 사용

```bash
line-linux                      # 앱 열기
line-linux update               # 공식 LINE 업데이트
line-linux doctor               # 설치 확인
line-linux autostart on         # 데스크톱 로그인 시 실행
line-linux autostart off        # 자동 시작 비활성화
line-linux uninstall            # 런처 제거, 앱 데이터 보존
```

`--lang ja`, `ko`, `zh`, `es`, `en`으로 도우미 언어를 선택합니다. 로케일을 감지하고 설치 중 선택한 언어를 기억합니다. 기본 README는 일본어입니다.

`install --no-launch`는 앱을 열지 않고 설치하며 `install --yes`는 패키지 설치를 승인합니다. 업데이트 전에 트레이 아이콘을 포함해 LINE을 종료하세요. 도우미 자체를 업데이트하려면 최신 저장소를 다운로드하고 `install`을 다시 실행하세요.

## 입력 및 데스크톱 통합

- 시스템 Fcitx5/IBus 설정에서 일본어, 한국어 또는 중국어 입력을 먼저 구성하세요. Wine은 Wayland에서도 X11/XIM 연결을 사용합니다.
- 도우미는 LINE용 글꼴과 Windows Qt 플랫폼을 설정하며 시스템 입력 설정은 바꾸지 않습니다.
- 클립보드 문제는 데스크톱의 XWayland 지원을 확인하세요. 트레이 아이콘이 없으면 패널을 확인하세요. 일부 패널에는 레거시 아이콘 표시를 위해 `xembedsniproxy`가 필요합니다.
- Hyprland 타일링으로 창이 잘리면 `line.exe` 창 클래스를 부동으로 설정하세요.

## 파일 및 문제 해결

| 항목 | 기본 위치 |
| --- | --- |
| 런처 | `~/.local/bin/line-linux` |
| 앱, 로그인 및 채팅 데이터 | `~/.local/share/line-linux/wine` |
| 로그 | `~/.local/state/line-linux` |
| 다운로드 캐시 | `~/.cache/line-linux` |

표준 XDG 데이터/설정/캐시/상태 변수를 사용하며 `XDG_BIN_HOME`으로 런처 디렉터리를 바꿀 수 있습니다. `uninstall`은 Wine 데이터 디렉터리를 보존합니다. 앱과 데이터를 완전히 삭제할 때만 직접 삭제하세요.

`line-linux doctor`부터 실행하세요. 설정 오류는 `install.log`, 실행 오류는 `run.log`에서 확인합니다. [Issues](https://github.com/Hybirdss/line-linux/issues)에 배포판, Wine 버전과 증상을 적어 주세요. 비밀번호, 인증 코드, 채팅 내용은 포함하지 마세요.

저장소에는 소스 코드만 있으며 LINE 또는 Microsoft 바이너리는 없습니다. 호환성 파일에는 고정 해시가 적용되고 전용 LINE Wine 환경에서만 사용됩니다.

**확인한 환경:** Arch Linux / Wine 11.15 (2026-09-16)에서 LINE 26.4.2.3957 새 설치, 재설정, 로그인 화면 실행, 한국어 표시, 자동 시작 설정, 런처 제거 시 데이터 보존을 확인했습니다. 계정 인증, 메시지·첨부 파일 송수신, 통화와 다른 배포판은 검증하지 않았습니다. LINE 또는 Wine 업데이트로 호환성이 달라질 수 있습니다.

[MIT License](LICENSE)는 도우미 코드에 적용됩니다. 앱과 상표의 권리는 LINE에 있습니다. [공식 LINE](https://line.me/) · [WineHQ](https://www.winehq.org/download)
