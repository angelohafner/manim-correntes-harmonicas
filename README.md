# Projeto Manim: Correntes Harmônicas

Este projeto gera uma animação didática com Manim Community Edition para mostrar que uma corrente distorcida pode ser representada como a soma da corrente fundamental com correntes harmônicas senoidais.

As expressões matemáticas foram implementadas com `MathTex` sempre que faz sentido, para melhorar a leitura de índices, frequências, equações e THD.

## Estrutura

- `main.py`: contém a cena `HarmonicCurrentsScene`, a lógica visual e as funções auxiliares para ondas, THD e espectro.
- `config.py`: contém a dataclass `HarmonicAnimationConfig` com os parâmetros principais da animação.
- `README.md`: documentação de instalação, execução e personalização.

## Dependências

- Python 3.10 ou superior
- Manim Community Edition
- NumPy
- Uma distribuição LaTeX instalada e acessível no sistema para suporte ao `MathTex`

## Como instalar

Crie e ative um ambiente virtual, depois instale as dependências:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install manim numpy
```

Se o seu sistema ainda não tiver LaTeX, instale uma distribuição como MiKTeX ou TeX Live.

## Como rodar a animação

No diretório do projeto, execute:

```powershell
manim -pqh main.py HarmonicCurrentsScene
```

Para um render mais rápido durante testes:

```powershell
manim -pql main.py HarmonicCurrentsScene
```

## Como alterar a configuração

Edite a classe `HarmonicAnimationConfig` em `config.py`.

Os campos principais são:

- `fundamental_frequency_hz`: frequência da componente fundamental.
- `fundamental_amplitude`: amplitude da corrente fundamental.
- `harmonic_orders`: ordens harmônicas que serão adicionadas progressivamente.
- `harmonic_amplitudes`: amplitudes de cada harmônica, em relação direta com a fundamental.
- `harmonic_phases_deg`: fases de cada harmônica em graus.
- `x_cycles`: quantidade de ciclos exibidos no eixo horizontal.
- `samples_per_cycle`: resolução numérica por ciclo.
- `animation_step_time`: tempo de animação por etapa de adição harmônica.
- `pause_time`: pausa entre etapas.
- `output_title`: título principal exibido no vídeo.

### Exemplo de personalização

```python
harmonic_orders = [3, 5, 9]
harmonic_amplitudes = [0.25, 0.18, 0.10]
harmonic_phases_deg = [0.0, 15.0, -10.0]
```

## O que a animação mostra

1. Tela inicial com título e subtítulo.
2. Exibição da corrente fundamental e da equação `i_1(t) = I_1 sin(omega t)`.
3. Adição progressiva das harmônicas, com atualização da forma de onda resultante.
4. Atualização do espectro harmônico em barras para as ordens `1`, `3`, `5`, `7` e `11`.
5. Atualização do THD em porcentagem, considerando apenas as harmônicas.
6. Cena final comparando senoide pura, onda distorcida final e espectro final.

## Observações

- O THD é calculado como `sqrt(sum(I_h^2)) / I_1`.
- A fundamental aparece no espectro como `100%`.
- As harmônicas aparecem como porcentagem da amplitude da fundamental.
- O cálculo do THD considera apenas as harmônicas, sem incluir a fundamental.
