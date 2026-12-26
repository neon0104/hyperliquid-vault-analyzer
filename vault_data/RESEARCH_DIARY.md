# 🧠 Hyperliquid Vault AI 자율 연구 및 지속 학습 일지 (Research Diary)

> 이 문서는 AI 퀀트 연구원이 매 시간 GitHub 오픈소스 퀀트 리서치, 수학적 모델, 온체인 시계열 데이터를 자율 학습하고 검증한 누적 연구 일지입니다.

---

<<<<<<< HEAD
## 📅 연구 기록: 2026-12-26 23:41:40
=======
## 🛰️ 실시간 상위 볼트 알파·리스크 레이더 (2026-12-26 23:39:26 | 국면: `BULL`)
- 스캔 대상: `72개` 상위 볼트 (`TVL >= $40k`) / 실시간 온체인 포지션 정밀 조회 `14개`

### 🚨 실시간 리스크·함정 경보
- **[WARN] `HIGH_MARGIN_USAGE` — Goon Edging**: 온체인 증거금 사용률 과다 (48.6%, 총레버리지 2.88x)
- **[CRITICAL] `CHRONIC_BLEEDER_OR_MDD_BREAK` — Symphony**: 역사적 MDD 경계/만성 하락 위험 (dd_rat 1.00, 180d -4.8%, OLS180 -1.31%/월 R²=0.53)
- **[WARN] `CAPITAL_EXODUS` — Symphony**: 자금 이탈 감지 (30d 리더 순유출 -23.7%, 14d 팔로워 순유출 -0.3%)

### 💎 미발굴 라이징스타 고알파 볼트 Top 8 (180일 우상향 OLS 검증)
- **Cold Process** (`TVL $276,359`, Skin `5.0%`): 180d `+91.5%` · 60d `+22.4%` · OLS `+14.36%/월 (R²=0.97)` · MDD `15.2%` · 보유최대상관 `+0.49`, uPnL +0.01%
- **+convexity** (`TVL $1,875,829`, Skin `22.7%`): 180d `+43.6%` · 60d `+31.5%` · OLS `+7.61%/월 (R²=0.78)` · MDD `12.2%` · 보유최대상관 `+0.79`, uPnL -0.02%
- **Passivbot Canon** (`TVL $47,673`, Skin `5.0%`): 180d `+27.7%` · 60d `+12.3%` · OLS `+4.92%/월 (R²=0.91)` · MDD `8.6%` · 보유최대상관 `+0.53`, uPnL -0.01%
- **FuturAI Labs - High Sharpe, Medium Volat** (`TVL $288,737`, Skin `5.0%`): 180d `+21.3%` · 60d `+16.8%` · OLS `+3.34%/월 (R²=0.59)` · MDD `6.5%` · 보유최대상관 `+0.42`, uPnL +3.32%
- **Edge & Hedge** (`TVL $559,792`, Skin `88.5%`): 180d `+11.8%` · 60d `+5.9%` · OLS `+2.60%/월 (R²=0.69)` · MDD `23.5%` · 보유최대상관 `+0.05`, uPnL +5.27%

### 🧪 외표본 검증 완료 전략 고도화 도전자 (승인 대기)
- **SGRA+ v3.6-Alpha (dd_rat > 0.80 감쇄)**: 역사적 MDD 경계(dd_rat>0.80) 함정 볼트 점수 감쇄 — 163d CAGR +81.4%->+89.7%, Sh 3.42->3.90, OffMDD 6.89%->5.35% (P1/P2/P3 전구간 개선, 11/14 오프셋 승)
- **비상탈출 쿨다운 동일리더/쌍둥이(corr>=0.85) 확장 가드**: Symphony 비상탈출 후 동일리더 쌍둥이 Sentiment Edge(corr +0.995) 우회 편입 원천 차단
- **SGRA+ v3.6-Balanced (C1 + 75/25 Equal/InvVol60)**: C1 + 고변동성 슬롯 완만 축소 — 163d CAGR +85.8%, Sh 3.92, Calmar 25.4, 최악 OffMDD 9.84% (<10%)

---

## 📅 연구 기록: 2026-12-26 23:39:26
### 🔬 주제: **Calmar Ratio & Omega Ratio 결합형 바벨 알파 엔진**
* **레퍼런스 출처**: `GitHub: skfolio / Shadwick & Keating (2002)`
* **수학적 모델**: $\Omega(L) = \frac{\int_L^\infty (1-F(x))dx}{\int_{-\infty}^L F(x)dx}$
* **핵심 가설**: MDD 대비 수익률(Calmar)로 초안정 Core 60%를 고정하고, 수익-손실 확률 분포 비율(Omega)로 Satellite 40%의 단기 폭발력을 결합하여 샤프 지수를 2배 이상 견인함.
* **검증 데이터**: `270 days (2026-02-27 ~ 2026-12-26)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.685` | Sortino `18.66` | Kelly `22.7%` | 30일 APR `704.62%` | Sharpe `2.94`
  - **OpenClaw**: Hurst `0.63` | Sortino `10.88` | Kelly `23.1%` | 30일 APR `463.99%` | Sharpe `3.37`
  - **BitRocket**: Hurst `0.626` | Sortino `7.46` | Kelly `22.3%` | 30일 APR `221.71%` | Sharpe `3.72`
  - **Hype $1 Club**: Hurst `0.805` | Sortino `3.87` | Kelly `1.9%` | 30일 APR `383.73%` | Sharpe `4.54`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-26 19:39:26
### 🔬 주제: **0.25x ~ 0.33x Fractional Kelly 기준 포지션 사이징**
* **레퍼런스 출처**: `GitHub: KellyPortfolio / J.L. Kelly (1956)`
* **수학적 모델**: $f^* = \gamma \times \frac{p(b+1) - 1}{b} \quad (\gamma = 0.30)$
* **핵심 가설**: 각 볼트의 최근 30일 승률(p)과 손익비(b)를 실시간 추정하여, 전체 자산의 파산 확률을 0%로 유지하면서 장기 복리 성장률을 극대화하는 수학적 최적 비중을 도출함.
* **검증 데이터**: `270 days (2026-02-27 ~ 2026-12-26)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **OpenClaw**: Hurst `0.63` | Sortino `10.88` | Kelly `23.1%` | 30일 APR `463.99%` | Sharpe `3.37`
  - **Bunny**: Hurst `0.685` | Sortino `18.66` | Kelly `22.7%` | 30일 APR `704.62%` | Sharpe `2.94`
  - **BitRocket**: Hurst `0.626` | Sortino `7.46` | Kelly `22.3%` | 30일 APR `221.71%` | Sharpe `3.72`
  - **Passivbot Canon**: Hurst `0.694` | Sortino `9.59` | Kelly `17.6%` | 30일 APR `62.78%` | Sharpe `6.86`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-26 15:39:30
### 🔬 주제: **하방 편차(Downside Deviation) 기반 Sortino Ratio 최적화**
* **레퍼런스 출처**: `GitHub: Riskfolio-Lib / Frank Sortino (1994)`
* **수학적 모델**: $Sortino = \frac{R_p - R_f}{\sqrt{\frac{1}{N}\sum_{t=1}^N \min(0, R_t - MAR)^2}}$
* **핵심 가설**: 상승 변동성은 수익 기회이므로 페널티를 주지 않고, 오직 '손실 변동성'만을 측정하는 Sortino Ratio로 볼트 위험도를 재평가하여 불필요한 저수익 배분을 제거함.
* **검증 데이터**: `270 days (2026-02-27 ~ 2026-12-26)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.685` | Sortino `18.66` | Kelly `22.7%` | 30일 APR `704.62%` | Sharpe `2.94`
  - **OpenClaw**: Hurst `0.63` | Sortino `10.88` | Kelly `23.1%` | 30일 APR `463.99%` | Sharpe `3.37`
  - **+convexity**: Hurst `0.703` | Sortino `10.24` | Kelly `14.0%` | 30일 APR `99.1%` | Sharpe `3.67`
  - **Passivbot Canon**: Hurst `0.694` | Sortino `9.59` | Kelly `17.6%` | 30일 APR `62.78%` | Sharpe `6.86`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-26 11:39:25
>>>>>>> 10d9f170267bbbccaad67d80c655cbbfea3e44d9
### 🔬 주제: **허스트 지수(Hurst Exponent) 기반 추세 vs 평균회귀 볼트 자동 판별**
* **레퍼런스 출처**: `GitHub: pyquant / Benoit Mandelbrot (Fractal Market Hypothesis)`
* **수학적 모델**: $H = \lim_{\tau \to \infty} \frac{\log(R/S)}{\log(\tau)}$
* **핵심 가설**: 볼트의 PnL 시계열에서 H > 0.5(지속적 추세) 볼트는 모멘텀 가속 전략에 배분하고, H < 0.5(평균회귀) 볼트는 딥바잉(Dip-Buyer) 전략에 배분하여 알파를 극대화함.
* **검증 데이터**: `267 days (2026-02-27 ~ 2026-12-23)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
<<<<<<< HEAD
  - **Helios Alpha V2**: Hurst `0.867` | Sortino `-6.58` | Kelly `0.0%` | 30일 APR `17.21%` | Sharpe `-2.27`
  - **Marvin**: Hurst `0.821` | Sortino `3.86` | Kelly `5.8%` | 30일 APR `7.83%` | Sharpe `2.88`
  - **L/S Momentum Strategy**: Hurst `0.752` | Sortino `1.6` | Kelly `7.0%` | 30일 APR `4.29%` | Sharpe `2.12`
  - **Passivbot Canon**: Hurst `0.75` | Sortino `9.79` | Kelly `19.1%` | 30일 APR `91.15%` | Sharpe `6.78`
=======
  - **ETHbotic**: Hurst `0.9` | Sortino `8.78` | Kelly `8.0%` | 30일 APR `166.18%` | Sharpe `3.05`
  - **Helios Alpha V2**: Hurst `0.867` | Sortino `-6.58` | Kelly `0.0%` | 30일 APR `25.5%` | Sharpe `-2.12`
  - **Quantitative Market Neutral Strategy**: Hurst `0.863` | Sortino `2.62` | Kelly `11.5%` | 30일 APR `32.28%` | Sharpe `2.67`
  - **Mad Scientists**: Hurst `0.814` | Sortino `1.34` | Kelly `0.0%` | 30일 APR `179.61%` | Sharpe `2.96`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-26 07:39:25
### 🔬 주제: **GARCH(1,1) 조건부 이분산성 모델을 이용한 볼트 변동성 스퀴즈 감지**
* **레퍼런스 출처**: `GitHub: arch / Tim Bollerslev (1986)`
* **수학적 모델**: $\sigma_t^2 = \omega + \alpha \epsilon_{t-1}^2 + \beta \sigma_{t-1}^2$
* **핵심 가설**: 볼트의 단기 변동성 클러스터링(Volatility Clustering)을 사전에 예측하여, 변동성 폭발 직전의 눌림목 볼트를 선취매하고 급격한 변동성 확장 시 비중을 자동 축소함.
* **검증 데이터**: `270 days (2026-02-27 ~ 2026-12-26)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.685` | Sortino `18.66` | Kelly `22.7%` | 30일 APR `704.62%` | Sharpe `2.94`
  - **OpenClaw**: Hurst `0.63` | Sortino `10.88` | Kelly `23.1%` | 30일 APR `463.99%` | Sharpe `3.37`
  - **BitRocket**: Hurst `0.626` | Sortino `7.46` | Kelly `22.3%` | 30일 APR `221.71%` | Sharpe `3.72`
  - **Hype $1 Club**: Hurst `0.805` | Sortino `3.87` | Kelly `1.9%` | 30일 APR `383.73%` | Sharpe `4.54`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-26 03:41:41
### 🔬 주제: **계층적 위험 패리티(Hierarchical Risk Parity, HRP) 머신러닝 군집화 자산 배분**
* **레퍼런스 출처**: `GitHub: Riskfolio-Lib / Marcos Lopez de Prado (2016)`
* **수학적 모델**: $w_i = w_i \times \frac{V_i^{-1}}{\sum V_j^{-1}}$
* **핵심 가설**: 전통적 공분산 역행렬의 수치적 불안정성을 극복하기 위해, 머신러닝 트리 군집화(Dendrogram)를 통해 상호 상관관계가 낮은 볼트들로 포트폴리오의 분산 효과를 극대화함.
* **검증 데이터**: `270 days (2026-02-27 ~ 2026-12-26)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.685` | Sortino `18.66` | Kelly `22.7%` | 30일 APR `704.62%` | Sharpe `2.94`
  - **OpenClaw**: Hurst `0.63` | Sortino `10.88` | Kelly `23.1%` | 30일 APR `463.99%` | Sharpe `3.37`
  - **BitRocket**: Hurst `0.626` | Sortino `7.46` | Kelly `22.3%` | 30일 APR `221.71%` | Sharpe `3.72`
  - **Hype $1 Club**: Hurst `0.805` | Sortino `3.87` | Kelly `1.9%` | 30일 APR `383.73%` | Sharpe `4.54`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-25 23:39:25
### 🔬 주제: **알파 감쇄 반감기(Alpha Decay Half-Life) 모델을 통한 선제적 익절/손절 타이밍**
* **레퍼런스 출처**: `GitHub: QuantConnect / Z. Kakushadze & J.A. Serur (2018)`
* **수학적 모델**: $t_{1/2} = \frac{\ln(2)}{\lambda}$
* **핵심 가설**: TVL 급증으로 인한 슬리피지 증가 및 전략 복제로 발생하는 알파 감쇄 곡선을 지수 감쇄 모델($A(t) = A_0 e^{-\lambda t}$)로 추적하여 최적의 이탈 시점을 산출함.
* **검증 데이터**: `269 days (2026-02-27 ~ 2026-12-25)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.659` | Sortino `19.23` | Kelly `22.2%` | 30일 APR `707.47%` | Sharpe `2.88`
  - **OpenClaw**: Hurst `0.488` | Sortino `10.76` | Kelly `23.1%` | 30일 APR `476.88%` | Sharpe `3.33`
  - **BitRocket**: Hurst `0.77` | Sortino `7.48` | Kelly `22.3%` | 30일 APR `223.51%` | Sharpe `3.74`
  - **Hype $1 Club**: Hurst `0.815` | Sortino `3.92` | Kelly `1.6%` | 30일 APR `236.97%` | Sharpe `4.48`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-25 19:39:25
### 🔬 주제: **칼만 필터(Kalman Filter) 기반 볼트 리더의 시장 베타 추종도 실시간 필터링**
* **레퍼런스 출처**: `GitHub: pykalman / R.E. Kalman (1960)`
* **수학적 모델**: $y_t = \alpha_t + \beta_t x_t + \epsilon_t, \quad \beta_t = \beta_{t-1} + \eta_t$
* **핵심 가설**: 비트코인(BTC) 가격 변동에 수동적으로 끌려가는 '가짜 알파' 볼트를 제거하고, 시장과 무관하게 독립적 수익을 창출하는 '순수 알파(Pure Alpha)' 리더 볼트를 필터링함.
* **검증 데이터**: `269 days (2026-02-27 ~ 2026-12-25)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.659` | Sortino `19.23` | Kelly `22.2%` | 30일 APR `707.47%` | Sharpe `2.88`
  - **OpenClaw**: Hurst `0.488` | Sortino `10.76` | Kelly `23.1%` | 30일 APR `476.88%` | Sharpe `3.33`
  - **BitRocket**: Hurst `0.77` | Sortino `7.48` | Kelly `22.3%` | 30일 APR `223.51%` | Sharpe `3.74`
  - **Hype $1 Club**: Hurst `0.815` | Sortino `3.92` | Kelly `1.6%` | 30일 APR `236.97%` | Sharpe `4.48`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-25 15:39:30
### 🔬 주제: **Calmar Ratio & Omega Ratio 결합형 바벨 알파 엔진**
* **레퍼런스 출처**: `GitHub: skfolio / Shadwick & Keating (2002)`
* **수학적 모델**: $\Omega(L) = \frac{\int_L^\infty (1-F(x))dx}{\int_{-\infty}^L F(x)dx}$
* **핵심 가설**: MDD 대비 수익률(Calmar)로 초안정 Core 60%를 고정하고, 수익-손실 확률 분포 비율(Omega)로 Satellite 40%의 단기 폭발력을 결합하여 샤프 지수를 2배 이상 견인함.
* **검증 데이터**: `269 days (2026-02-27 ~ 2026-12-25)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.659` | Sortino `19.23` | Kelly `22.2%` | 30일 APR `707.47%` | Sharpe `2.88`
  - **OpenClaw**: Hurst `0.488` | Sortino `10.76` | Kelly `23.1%` | 30일 APR `476.88%` | Sharpe `3.33`
  - **BitRocket**: Hurst `0.77` | Sortino `7.48` | Kelly `22.3%` | 30일 APR `223.51%` | Sharpe `3.74`
  - **Hype $1 Club**: Hurst `0.815` | Sortino `3.92` | Kelly `1.6%` | 30일 APR `236.97%` | Sharpe `4.48`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-25 11:39:25
### 🔬 주제: **0.25x ~ 0.33x Fractional Kelly 기준 포지션 사이징**
* **레퍼런스 출처**: `GitHub: KellyPortfolio / J.L. Kelly (1956)`
* **수학적 모델**: $f^* = \gamma \times \frac{p(b+1) - 1}{b} \quad (\gamma = 0.30)$
* **핵심 가설**: 각 볼트의 최근 30일 승률(p)과 손익비(b)를 실시간 추정하여, 전체 자산의 파산 확률을 0%로 유지하면서 장기 복리 성장률을 극대화하는 수학적 최적 비중을 도출함.
* **검증 데이터**: `269 days (2026-02-27 ~ 2026-12-25)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **OpenClaw**: Hurst `0.488` | Sortino `10.76` | Kelly `23.1%` | 30일 APR `476.88%` | Sharpe `3.33`
  - **BitRocket**: Hurst `0.77` | Sortino `7.48` | Kelly `22.3%` | 30일 APR `223.51%` | Sharpe `3.74`
  - **Bunny**: Hurst `0.659` | Sortino `19.23` | Kelly `22.2%` | 30일 APR `707.47%` | Sharpe `2.88`
  - **Passivbot Canon**: Hurst `0.665` | Sortino `9.61` | Kelly `17.7%` | 30일 APR `59.15%` | Sharpe `6.82`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-25 07:39:25
### 🔬 주제: **하방 편차(Downside Deviation) 기반 Sortino Ratio 최적화**
* **레퍼런스 출처**: `GitHub: Riskfolio-Lib / Frank Sortino (1994)`
* **수학적 모델**: $Sortino = \frac{R_p - R_f}{\sqrt{\frac{1}{N}\sum_{t=1}^N \min(0, R_t - MAR)^2}}$
* **핵심 가설**: 상승 변동성은 수익 기회이므로 페널티를 주지 않고, 오직 '손실 변동성'만을 측정하는 Sortino Ratio로 볼트 위험도를 재평가하여 불필요한 저수익 배분을 제거함.
* **검증 데이터**: `269 days (2026-02-27 ~ 2026-12-25)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.659` | Sortino `19.23` | Kelly `22.2%` | 30일 APR `707.47%` | Sharpe `2.88`
  - **OpenClaw**: Hurst `0.488` | Sortino `10.76` | Kelly `23.1%` | 30일 APR `476.88%` | Sharpe `3.33`
  - **+convexity**: Hurst `0.738` | Sortino `10.26` | Kelly `14.0%` | 30일 APR `105.02%` | Sharpe `3.65`
  - **Passivbot Canon**: Hurst `0.665` | Sortino `9.61` | Kelly `17.7%` | 30일 APR `59.15%` | Sharpe `6.82`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-25 03:41:41
### 🔬 주제: **허스트 지수(Hurst Exponent) 기반 추세 vs 평균회귀 볼트 자동 판별**
* **레퍼런스 출처**: `GitHub: pyquant / Benoit Mandelbrot (Fractal Market Hypothesis)`
* **수학적 모델**: $H = \lim_{\tau \to \infty} \frac{\log(R/S)}{\log(\tau)}$
* **핵심 가설**: 볼트의 PnL 시계열에서 H > 0.5(지속적 추세) 볼트는 모멘텀 가속 전략에 배분하고, H < 0.5(평균회귀) 볼트는 딥바잉(Dip-Buyer) 전략에 배분하여 알파를 극대화함.
* **검증 데이터**: `269 days (2026-02-27 ~ 2026-12-25)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Helios Alpha V2**: Hurst `0.867` | Sortino `-6.58` | Kelly `0.0%` | 30일 APR `16.35%` | Sharpe `-2.13`
  - **Quantitative Market Neutral Strategy**: Hurst `0.847` | Sortino `2.7` | Kelly `11.3%` | 30일 APR `34.45%` | Sharpe `3.27`
  - **Mad Scientists**: Hurst `0.836` | Sortino `1.38` | Kelly `0.0%` | 30일 APR `91.68%` | Sharpe `2.91`
  - **Hype $1 Club**: Hurst `0.815` | Sortino `3.92` | Kelly `1.6%` | 30일 APR `236.97%` | Sharpe `4.48`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-24 23:39:26
### 🔬 주제: **GARCH(1,1) 조건부 이분산성 모델을 이용한 볼트 변동성 스퀴즈 감지**
* **레퍼런스 출처**: `GitHub: arch / Tim Bollerslev (1986)`
* **수학적 모델**: $\sigma_t^2 = \omega + \alpha \epsilon_{t-1}^2 + \beta \sigma_{t-1}^2$
* **핵심 가설**: 볼트의 단기 변동성 클러스터링(Volatility Clustering)을 사전에 예측하여, 변동성 폭발 직전의 눌림목 볼트를 선취매하고 급격한 변동성 확장 시 비중을 자동 축소함.
* **검증 데이터**: `268 days (2026-02-27 ~ 2026-12-24)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.625` | Sortino `19.86` | Kelly `23.8%` | 30일 APR `702.02%` | Sharpe `2.91`
  - **OpenClaw**: Hurst `0.586` | Sortino `10.87` | Kelly `23.1%` | 30일 APR `476.73%` | Sharpe `3.37`
  - **BitRocket**: Hurst `0.776` | Sortino `7.48` | Kelly `21.2%` | 30일 APR `224.65%` | Sharpe `3.74`
  - **Hype $1 Club**: Hurst `0.891` | Sortino `3.9` | Kelly `0.8%` | 30일 APR `298.23%` | Sharpe `4.52`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-24 19:39:25
### 🔬 주제: **계층적 위험 패리티(Hierarchical Risk Parity, HRP) 머신러닝 군집화 자산 배분**
* **레퍼런스 출처**: `GitHub: Riskfolio-Lib / Marcos Lopez de Prado (2016)`
* **수학적 모델**: $w_i = w_i \times \frac{V_i^{-1}}{\sum V_j^{-1}}$
* **핵심 가설**: 전통적 공분산 역행렬의 수치적 불안정성을 극복하기 위해, 머신러닝 트리 군집화(Dendrogram)를 통해 상호 상관관계가 낮은 볼트들로 포트폴리오의 분산 효과를 극대화함.
* **검증 데이터**: `268 days (2026-02-27 ~ 2026-12-24)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.625` | Sortino `19.86` | Kelly `23.8%` | 30일 APR `702.02%` | Sharpe `2.91`
  - **OpenClaw**: Hurst `0.586` | Sortino `10.87` | Kelly `23.1%` | 30일 APR `476.73%` | Sharpe `3.37`
  - **BitRocket**: Hurst `0.776` | Sortino `7.48` | Kelly `21.2%` | 30일 APR `224.65%` | Sharpe `3.74`
  - **Hype $1 Club**: Hurst `0.891` | Sortino `3.9` | Kelly `0.8%` | 30일 APR `298.23%` | Sharpe `4.52`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-24 15:39:30
### 🔬 주제: **알파 감쇄 반감기(Alpha Decay Half-Life) 모델을 통한 선제적 익절/손절 타이밍**
* **레퍼런스 출처**: `GitHub: QuantConnect / Z. Kakushadze & J.A. Serur (2018)`
* **수학적 모델**: $t_{1/2} = \frac{\ln(2)}{\lambda}$
* **핵심 가설**: TVL 급증으로 인한 슬리피지 증가 및 전략 복제로 발생하는 알파 감쇄 곡선을 지수 감쇄 모델($A(t) = A_0 e^{-\lambda t}$)로 추적하여 최적의 이탈 시점을 산출함.
* **검증 데이터**: `268 days (2026-02-27 ~ 2026-12-24)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.625` | Sortino `19.86` | Kelly `23.8%` | 30일 APR `702.02%` | Sharpe `2.91`
  - **OpenClaw**: Hurst `0.586` | Sortino `10.87` | Kelly `23.1%` | 30일 APR `476.73%` | Sharpe `3.37`
  - **BitRocket**: Hurst `0.776` | Sortino `7.48` | Kelly `21.2%` | 30일 APR `224.65%` | Sharpe `3.74`
  - **Hype $1 Club**: Hurst `0.891` | Sortino `3.9` | Kelly `0.8%` | 30일 APR `298.23%` | Sharpe `4.52`
>>>>>>> 10d9f170267bbbccaad67d80c655cbbfea3e44d9

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---
