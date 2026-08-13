<html>
<body>
<!--StartFragment--><html><head></head><body><h1>UV 모노리포 전략 (uv Workspace 설정 가이드)</h1>
<blockquote>
<p>참고 문서: <a href="https://docs.astral.sh/uv/concepts/projects/workspaces/">uv 공식 문서 - Using workspaces</a></p>
</blockquote>
<p>이 문서는 <code>uv</code>의 워크스페이스(workspace) 기능을 이용해 하나의 저장소(모노리포) 안에서 여러 파이썬 패키지를 함께 관리하는 방법을 초보자 기준으로 정리한 가이드입니다.</p>
<hr>
<h2>1. 워크스페이스란 무엇인가</h2>
<p><code>uv</code>의 워크스페이스는 Rust의 패키지 매니저 Cargo가 제공하는 워크스페이스 개념에서 착안한 기능입니다. 함께 관리되는 하나 이상의 패키지 묶음을 의미하며, 이 묶음에 속한 개별 패키지를 <strong>워크스페이스 멤버(workspace member)</strong> 라고 부릅니다.</p>
<p>워크스페이스는 큰 코드베이스를 여러 개의 작은 패키지로 나누어 관리할 때 유용합니다. 예를 들어 다음과 같은 구조를 생각해볼 수 있습니다.</p>
<ul>
<li>FastAPI 기반의 웹 애플리케이션 (루트 프로젝트)</li>
<li>그 애플리케이션이 의존하는, 별도로 버전 관리되는 여러 라이브러리 패키지들</li>
</ul>
<p>이 모든 패키지가 같은 Git 저장소 안에 존재하면서도, 각자 독립적인 <code>pyproject.toml</code>을 가질 수 있습니다.</p>
<h3>핵심 동작 원리</h3>
<ul>
<li>워크스페이스에 속한 <strong>각 패키지는 자신만의 <code>pyproject.toml</code>을 가집니다.</strong></li>
<li>하지만 <strong>잠금 파일(lockfile)은 워크스페이스 전체에서 단 하나만 공유</strong>됩니다. 이를 통해 워크스페이스 내 모든 패키지가 일관된 의존성 버전 조합으로 동작함이 보장됩니다.</li>
<li><code>uv lock</code> 명령은 워크스페이스 전체를 대상으로 동작합니다.</li>
<li><code>uv run</code>과 <code>uv sync</code>는 기본적으로 워크스페이스 루트를 대상으로 동작하지만, <code>--package</code> 옵션을 붙이면 워크스페이스 내 어느 디렉터리에서 실행하든 특정 멤버 패키지를 지정해 명령을 실행할 수 있습니다.</li>
</ul>
<hr>
<h2>2. 워크스페이스 시작하기 (Getting started)</h2>
<p>워크스페이스를 만들려면 루트가 될 패키지의 <code>pyproject.toml</code>에 <code>[tool.uv.workspace]</code> 테이블을 추가합니다. 이 테이블이 존재하는 순간, 해당 패키지를 루트로 하는 워크스페이스가 암묵적으로 생성됩니다.</p>
<blockquote>
<p><strong>팁</strong>: 이미 존재하는 워크스페이스 안에서 <code>uv init</code>을 실행하면, 새로 만들어진 패키지는 자동으로 해당 워크스페이스의 멤버로 등록됩니다. 만약 워크스페이스 루트에 아직 <code>[tool.uv.workspace]</code> 테이블이 없다면 자동으로 생성해줍니다.</p>
</blockquote>
<p><code>[tool.uv.workspace]</code> 테이블에는 다음 두 개의 키를 지정할 수 있습니다.</p>

키 | 필수 여부 | 설명
-- | -- | --
members | 필수 | 워크스페이스 멤버로 포함할 디렉터리 목록 (glob 패턴 가능)
exclude | 선택 | 멤버에서 제외할 디렉터리 목록 (glob 패턴 가능)


<h3>예시: 루트 <code>pyproject.toml</code></h3>
<pre><code class="language-toml">[project]
name = "albatross"
version = "0.1.0"
requires-python = "&gt;=3.12"
dependencies = ["bird-feeder", "tqdm&gt;=4,&lt;5"]

[tool.uv.sources]
bird-feeder = { workspace = true }

[tool.uv.workspace]
members = ["packages/*"]
exclude = ["packages/seeds"]
</code></pre>
<p>이 예시에서:</p>
<ul>
<li><code>members = ["packages/*"]</code>는 <code>packages</code> 디렉터리 아래의 모든 하위 디렉터리를 워크스페이스 멤버 후보로 지정합니다.</li>
<li><code>exclude = ["packages/seeds"]</code>는 그중 <code>packages/seeds</code> 디렉터리는 멤버에서 제외합니다.</li>
<li><code>members</code> glob에 포함되고 <code>exclude</code> glob에 포함되지 않은 모든 디렉터리는 <strong>반드시 자신의 <code>pyproject.toml</code> 파일을 가지고 있어야</strong> 합니다.</li>
<li>워크스페이스 멤버는 애플리케이션(application)일 수도 있고 라이브러리(library)일 수도 있으며, 둘 다 워크스페이스에서 지원됩니다.</li>
<li><strong>워크스페이스는 항상 루트를 가지며, 루트 자신도 하나의 워크스페이스 멤버입니다.</strong> 위 예시에서는 <code>albatross</code>가 워크스페이스 루트입니다.</li>
</ul>
<p>기본적으로 <code>uv run</code>과 <code>uv sync</code>는 워크스페이스 루트를 대상으로 동작합니다. 즉 위 예시에서 <code>uv run</code>과 <code>uv run --package albatross</code>는 동일하게 동작하며, <code>bird-feeder</code> 패키지에서 명령을 실행하고 싶다면 <code>uv run --package bird-feeder</code>를 사용합니다.</p>
<hr>
<h2>3. 워크스페이스 소스 (Workspace sources)</h2>
<p>워크스페이스 안에서 한 패키지가 다른 멤버 패키지에 의존하려면, <code>[tool.uv.sources]</code> 테이블에서 해당 의존성을 워크스페이스 소스로 지정해야 합니다.</p>
<pre><code class="language-toml">[project]
name = "albatross"
version = "0.1.0"
requires-python = "&gt;=3.12"
dependencies = ["bird-feeder", "tqdm&gt;=4,&lt;5"]

[tool.uv.sources]
bird-feeder = { workspace = true }

[tool.uv.workspace]
members = ["packages/*"]

[build-system]
requires = ["uv_build&gt;=0.11.25,&lt;0.12"]
build-backend = "uv_build"
</code></pre>
<p>여기서 <code>bird-feeder = { workspace = true }</code>는 <code>bird-feeder</code> 의존성을 PyPI 같은 외부 레지스트리가 아니라 <strong>워크스페이스 내부에서</strong> 가져오도록 지정합니다.</p>
<blockquote>
<p><strong>참고</strong>: 워크스페이스 멤버 간의 의존성은 기본적으로 editable(수정 가능) 상태로 설치됩니다. 즉 <code>bird-feeder</code>의 소스 코드를 수정하면 별도의 재설치 없이 <code>albatross</code>에서 즉시 반영됩니다.</p>
</blockquote>
<h3>소스 상속 규칙</h3>
<p>워크스페이스 루트에 정의된 <code>[tool.uv.sources]</code>는 별도로 재정의하지 않는 한 모든 멤버에 그대로 적용됩니다.</p>
<pre><code class="language-toml">[project]
name = "albatross"
version = "0.1.0"
requires-python = "&gt;=3.12"
dependencies = ["bird-feeder", "tqdm&gt;=4,&lt;5"]

[tool.uv.sources]
bird-feeder = { workspace = true }
tqdm = { git = "https://github.com/tqdm/tqdm" }

[tool.uv.workspace]
members = ["packages/*"]

[build-system]
requires = ["uv_build&gt;=0.11.25,&lt;0.12"]
build-backend = "uv_build"
</code></pre>
<p>이 경우 각 멤버는 자신의 <code>pyproject.toml</code>에서 <code>tqdm</code>에 대한 소스를 따로 지정하지 않는 한, 기본적으로 GitHub 저장소에서 <code>tqdm</code>을 설치합니다.</p>
<blockquote>
<p><strong>주의</strong>: 만약 특정 멤버가 자신의 <code>pyproject.toml</code>에서 어떤 의존성에 대해 <code>[tool.uv.sources]</code>를 직접 지정하면, 워크스페이스 루트의 동일 의존성 소스 설정은 완전히 무시됩니다. 이는 루트 쪽 소스 설정에 마커(marker) 조건이 걸려 있어 현재 플랫폼과 일치하지 않는 경우에도 마찬가지입니다.</p>
</blockquote>
<hr>
<h2>4. 워크스페이스 레이아웃 (Workspace layouts)</h2>
<p>가장 흔한 워크스페이스 구조는 "루트 프로젝트 + 여러 부속 라이브러리" 형태입니다. 위에서 다룬 예시를 실제 디렉터리 구조로 표현하면 다음과 같습니다.</p>
<pre><code>albatross
├── packages
│   ├── bird-feeder
│   │   ├── pyproject.toml
│   │   └── src
│   │       └── bird_feeder
│   │           ├── __init__.py
│   │           └── foo.py
│   └── seeds
│       ├── pyproject.toml
│       └── src
│           └── seeds
│               ├── __init__.py
│               └── bar.py
├── pyproject.toml
├── README.md
├── uv.lock
└── src
    └── albatross
        └── main.py
</code></pre>
<p><code>seeds</code> 디렉터리는 루트 <code>pyproject.toml</code>의 <code>exclude</code> 목록에 포함되어 있으므로, 이 워크스페이스는 실질적으로 <code>albatross</code>(루트)와 <code>bird-feeder</code>, 총 두 개의 멤버로 구성됩니다.</p>
<hr>
<h2>5. 실습: 워크스페이스 처음부터 만들어보기</h2>
<p>아래는 위 문서 내용을 바탕으로 한, 초보자를 위한 단계별 실습 절차입니다.</p>
<h3>5-1. 루트 프로젝트 생성</h3>
<pre><code class="language-bash">uv init albatross
cd albatross
</code></pre>
<h3>5-2. 멤버 패키지 디렉터리 준비 및 생성</h3>
<pre><code class="language-bash">mkdir -p packages
uv init --lib packages/bird-feeder
uv init --lib packages/seeds
</code></pre>
<blockquote>
<p><code>uv init</code> 팁에서 설명한 대로, 이미 워크스페이스가 구성된 상태에서 위 명령을 실행하면 새 패키지가 자동으로 워크스페이스 멤버로 등록됩니다. 아직 워크스페이스가 없다면, 다음 단계에서 루트 <code>pyproject.toml</code>에 <code>[tool.uv.workspace]</code>를 직접 추가해야 합니다.</p>
</blockquote>
<h3>5-3. 루트 <code>pyproject.toml</code>에 워크스페이스 선언 추가</h3>
<pre><code class="language-toml">[tool.uv.workspace]
members = ["packages/*"]
exclude = ["packages/seeds"]
</code></pre>
<h3>5-4. 멤버 패키지를 루트의 의존성으로 추가</h3>
<pre><code class="language-bash">uv add bird-feeder --editable packages/bird-feeder
</code></pre>
<p>또는 <code>pyproject.toml</code>을 직접 편집해 아래처럼 지정할 수도 있습니다.</p>
<pre><code class="language-toml">[project]
dependencies = ["bird-feeder"]

[tool.uv.sources]
bird-feeder = { workspace = true }
</code></pre>
<h3>5-5. 잠금 및 동기화</h3>
<pre><code class="language-bash">uv lock
uv sync
</code></pre>
<p><code>uv lock</code>은 워크스페이스 전체(제외된 <code>seeds</code>는 포함되지 않음)를 대상으로 하나의 <code>uv.lock</code> 파일을 생성합니다.</p>
<h3>5-6. 명령 실행</h3>
<pre><code class="language-bash"># 루트(albatross) 대상 실행 (기본값)
uv run python -m albatross.main

# 특정 멤버(bird-feeder) 대상 실행
uv run --package bird-feeder python -m bird_feeder.foo
</code></pre>
<hr>
<h2>6. 워크스페이스를 언제 사용하고, 언제 사용하지 말아야 하는가</h2>
<h3>적합한 경우</h3>
<p>워크스페이스는 하나의 저장소 안에서 서로 연결된 여러 패키지를 함께 개발할 때 적합합니다. 코드베이스가 커질수록, 이를 각자 독립적인 의존성과 버전 제약을 가진 더 작은 패키지들로 분리하는 것이 유지보수에 유리할 수 있습니다.</p>
<p>대표적인 활용 사례는 다음과 같습니다.</p>
<ul>
<li>코어 라이브러리와 CLI를 분리해, 서로 독립적으로 테스트할 수 있도록 구성하는 경우 (uv 프로젝트 자체가 이런 구조를 취하고 있습니다.)</li>
<li>성능이 중요한 부분을 Rust, C++ 등으로 작성된 확장 모듈로 분리한 라이브러리</li>
<li>루트 패키지에 의존하는 각각의 플러그인을 별도의 워크스페이스 멤버로 구성하는 플러그인 시스템</li>
</ul>
<h3>부적합한 경우</h3>
<p>워크스페이스는 멤버 간에 <strong>서로 충돌하는 요구사항이 있거나, 멤버마다 독립된 가상환경이 필요한 경우에는 적합하지 않습니다.</strong> 이런 상황에서는 워크스페이스 대신 <strong>경로 의존성(path dependency)</strong> 을 사용하는 편이 낫습니다.</p>
<pre><code class="language-toml">[project]
name = "albatross"
version = "0.1.0"
requires-python = "&gt;=3.12"
dependencies = ["bird-feeder", "tqdm&gt;=4,&lt;5"]

[tool.uv.sources]
bird-feeder = { path = "packages/bird-feeder" }

[build-system]
requires = ["uv_build&gt;=0.11.25,&lt;0.12"]
build-backend = "uv_build"
</code></pre>
<p>이 방식은 워크스페이스와 유사한 이점을 제공하면서도, 의존성 해석과 가상환경 관리를 더 세밀하게 제어할 수 있습니다. 다만 <code>uv run --package</code>를 사용할 수 없게 되므로, 명령은 반드시 해당 패키지 디렉터리에서 직접 실행해야 합니다.</p>
<h3>추가로 알아두어야 할 제약사항</h3>
<ul>
<li>워크스페이스는 전체 워크스페이스에 대해 <strong>단 하나의 <code>requires-python</code></strong> 만을 강제하며, 이는 모든 멤버의 <code>requires-python</code> 값의 교집합으로 결정됩니다. 만약 워크스페이스 내 다른 멤버들이 지원하지 않는 파이썬 버전으로 특정 멤버를 테스트해야 한다면, <code>uv pip</code>을 이용해 해당 멤버를 별도의 가상환경에 설치해야 할 수 있습니다.</li>
<li>파이썬은 언어 차원에서 의존성 격리를 제공하지 않기 때문에, <code>uv</code>도 어떤 패키지가 자신이 선언한 의존성 외의 것을 실제로 import하지 않는다는 것까지는 보장할 수 없습니다. 워크스페이스의 경우, 한 멤버가 다른 멤버가 선언한 의존성을 import하지 않는다는 것도 마찬가지로 보장되지 않습니다.</li>
</ul>
<hr>
<h2>7. 요약 체크리스트</h2>
<ul>
<li>[ ] 루트 <code>pyproject.toml</code>에 <code>[tool.uv.workspace]</code>와 <code>members</code> (필요 시 <code>exclude</code>) 지정</li>
<li>[ ] <code>members</code> glob에 해당하는 모든 디렉터리에 각각의 <code>pyproject.toml</code> 존재 확인</li>
<li>[ ] 멤버 간 의존이 필요한 경우 <code>[tool.uv.sources]</code>에 <code>{ workspace = true }</code> 지정</li>
<li>[ ] <code>uv lock</code>으로 워크스페이스 전체 잠금 파일 생성</li>
<li>[ ] <code>uv sync</code> / <code>uv run</code>은 기본적으로 루트 대상, 특정 멤버는 <code>--package</code> 옵션 사용</li>
<li>[ ] 멤버 간 요구사항이 충돌하거나 독립 가상환경이 필요하면 워크스페이스 대신 경로 의존성 고려</li>
</ul>
<hr>
<p><em>본 문서는 <a href="https://docs.astral.sh/uv/concepts/projects/workspaces/">uv 공식 문서 - Using workspaces</a> (2026년 6월 26일 기준)를 참고하여 정리되었습니다. 최신 사양은 공식 문서를 통해 다시 확인하시기를 권장드립니다.</em></p></body></html><!--EndFragment-->
</body>
</html># UV 모노리포 전략 (uv Workspace 설정 가이드)

> 참고 문서: [[uv 공식 문서 - Using workspaces](https://docs.astral.sh/uv/concepts/projects/workspaces/)](https://docs.astral.sh/uv/concepts/projects/workspaces/)