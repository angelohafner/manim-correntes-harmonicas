from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from manim import (
    Axes,
    BOLD,
    Create,
    DashedLine,
    DOWN,
    FadeIn,
    FadeOut,
    LEFT,
    Line,
    MathTex,
    ORIGIN,
    PI,
    Polygon,
    RIGHT,
    Scene,
    Text,
    Transform,
    SurroundingRectangle,
    UP,
    VGroup,
    VMobject,
    Write,
    config as manim_config,
)

from config import HarmonicAnimationConfig


DARK_BACKGROUND = "#08111F"
TEXT_COLOR = "#EAF2FF"
MUTED_TEXT_COLOR = "#A8BDD6"
AXIS_COLOR = "#D8E7F6"
GRID_COLOR = "#3A4E67"
FUNDAMENTAL_COLOR = "#4CC9F0"
CURRENT_HARMONIC_COLOR = "#F9844A"
RESULTING_CURRENT_COLOR = "#F9C74F"
SPECTRUM_FUNDAMENTAL_COLOR = "#43AA8B"
SPECTRUM_HARMONIC_COLOR = "#B76632"
SPECTRUM_ACTIVE_COLOR = CURRENT_HARMONIC_COLOR
SPECTRUM_INACTIVE_COLOR = "#55677E"
TEXT_FONT = "Noto Sans"

manim_config.background_color = DARK_BACKGROUND


@dataclass
class HarmonicStageData:
    order: int
    frequency_hz: float
    amplitude: float
    phase_deg: float
    harmonic_waveform: np.ndarray
    total_waveform: np.ndarray
    included_orders: list[int]
    included_amplitudes: list[float]
    spectrum_percentages: dict[int, float]
    thd_percent: float


def build_cycle_axis(animation_config: HarmonicAnimationConfig) -> np.ndarray:
    sample_count = animation_config.samples_per_cycle * animation_config.x_cycles + 1
    return np.linspace(0.0, float(animation_config.x_cycles), sample_count)


def compute_waveform_for_order(
    cycle_axis: np.ndarray,
    order: int,
    amplitude: float,
    phase_deg: float,
) -> np.ndarray:
    phase_rad = math.radians(phase_deg)
    electrical_angle = 2.0 * math.pi * float(order) * cycle_axis
    return amplitude * np.sin(electrical_angle + phase_rad)


def compute_thd_ratio(fundamental_amplitude: float, harmonic_amplitudes: list[float]) -> float:
    harmonic_square_sum = 0.0

    for amplitude in harmonic_amplitudes:
        harmonic_square_sum = harmonic_square_sum + amplitude * amplitude

    return math.sqrt(harmonic_square_sum) / fundamental_amplitude


def compute_thd_percent(fundamental_amplitude: float, harmonic_amplitudes: list[float]) -> float:
    return 100.0 * compute_thd_ratio(fundamental_amplitude, harmonic_amplitudes)


def build_spectrum_percentages(
    animation_config: HarmonicAnimationConfig,
    included_orders: list[int],
    included_amplitudes: list[float],
) -> dict[int, float]:
    display_orders = [1] + list(animation_config.harmonic_orders)
    percentages: dict[int, float] = {}

    for order in display_orders:
        if order == 1:
            percentages[order] = 100.0
        else:
            percentages[order] = 0.0

    index = 0
    while index < len(included_orders):
        order = included_orders[index]
        amplitude = included_amplitudes[index]
        percentages[order] = 100.0 * amplitude / animation_config.fundamental_amplitude
        index = index + 1

    return percentages


def build_stage_data(
    animation_config: HarmonicAnimationConfig,
    cycle_axis: np.ndarray,
    fundamental_waveform: np.ndarray,
) -> list[HarmonicStageData]:
    stages: list[HarmonicStageData] = []
    total_waveform = np.array(fundamental_waveform)
    included_orders: list[int] = []
    included_amplitudes: list[float] = []

    index = 0
    while index < len(animation_config.harmonic_orders):
        order = animation_config.harmonic_orders[index]
        amplitude = animation_config.harmonic_amplitudes[index]
        phase_deg = animation_config.harmonic_phases_deg[index]
        harmonic_waveform = compute_waveform_for_order(cycle_axis, order, amplitude, phase_deg)

        total_waveform = total_waveform + harmonic_waveform
        included_orders = included_orders + [order]
        included_amplitudes = included_amplitudes + [amplitude]

        stage = HarmonicStageData(
            order=order,
            frequency_hz=float(order) * animation_config.fundamental_frequency_hz,
            amplitude=amplitude,
            phase_deg=phase_deg,
            harmonic_waveform=harmonic_waveform,
            total_waveform=np.array(total_waveform),
            included_orders=list(included_orders),
            included_amplitudes=list(included_amplitudes),
            spectrum_percentages=build_spectrum_percentages(
                animation_config,
                included_orders,
                included_amplitudes,
            ),
            thd_percent=compute_thd_percent(
                animation_config.fundamental_amplitude,
                included_amplitudes,
            ),
        )
        stages.append(stage)
        index = index + 1

    return stages


def compute_wave_limit(waveforms: list[np.ndarray]) -> float:
    max_abs_value = 1.0

    for waveform in waveforms:
        waveform_abs_max = float(np.max(np.abs(waveform)))
        if waveform_abs_max > max_abs_value:
            max_abs_value = waveform_abs_max

    padded_limit = max_abs_value + 0.15
    rounded_limit = math.ceil(padded_limit * 2.0) / 2.0
    return rounded_limit


def format_phase_tex(phase_deg: float) -> str:
    if abs(phase_deg) < 1e-9:
        return ""

    if phase_deg > 0.0:
        return f" + {phase_deg:.0f}^\\circ"

    return f" - {abs(phase_deg):.0f}^\\circ"


def build_total_equation_tex(included_orders: list[int]) -> str:
    terms = [r"i_1(t)"]

    for order in included_orders:
        terms.append(rf"i_{{{order}}}(t)")

    joined_terms = "+".join(terms)
    return rf"i(t)={joined_terms}"


def build_component_equation_tex(order: int, amplitude: float, phase_deg: float) -> str:
    if order == 1:
        return r"i_1(t) = I_1 \sin(\omega t)"

    phase_tex = format_phase_tex(phase_deg)
    amplitude_tex = f"{amplitude:.2f}"
    return rf"i_{{{order}}}(t) = {amplitude_tex} I_1 \sin({order}\omega t{phase_tex})"


def build_frequency_tex(order: int, frequency_hz: float) -> str:
    if order == 1:
        return rf"f_1 = {frequency_hz:.0f}\,\mathrm{{Hz}}"

    return rf"f_{{{order}}} = {order} f_1 = {frequency_hz:.0f}\,\mathrm{{Hz}}"


def build_thd_tex(thd_percent: float) -> str:
    return rf"\mathrm{{THD}} = {thd_percent:.1f}\%"


def create_text_label(text_value: str, font_size: int = 28, max_width: float | None = None) -> Text:
    text_mobject = Text(
        text_value,
        font=TEXT_FONT,
        color=TEXT_COLOR,
        font_size=font_size,
    )

    if max_width is not None and text_mobject.width > max_width:
        text_mobject.scale_to_fit_width(max_width)

    return text_mobject


def create_math_label(
    tex_value: str,
    font_size: int = 36,
    max_width: float | None = None,
    color: str = TEXT_COLOR,
) -> MathTex:
    math_mobject = MathTex(
        tex_value,
        color=color,
        font_size=font_size,
    )

    if max_width is not None and math_mobject.width > max_width:
        math_mobject.scale_to_fit_width(max_width)

    return math_mobject


def create_thd_group(thd_percent: float, max_width: float) -> VGroup:
    thd_math = create_math_label(build_thd_tex(thd_percent), font_size=32, max_width=max_width)
    thd_message = Text(
        "Quanto maior o THD,\nmaior a distorção da corrente.",
        font=TEXT_FONT,
        color=MUTED_TEXT_COLOR,
        font_size=21,
        line_spacing=0.75,
    )

    if thd_message.width > max_width:
        thd_message.scale_to_fit_width(max_width)

    thd_group = VGroup(thd_math, thd_message)
    thd_group.arrange(DOWN, aligned_edge=LEFT, buff=0.16)
    return thd_group


def create_info_panel(
    order: int,
    frequency_hz: float,
    amplitude: float,
    phase_deg: float,
    included_orders: list[int],
    thd_percent: float,
    max_width: float,
) -> VGroup:
    component_color = FUNDAMENTAL_COLOR
    if order > 1:
        component_color = CURRENT_HARMONIC_COLOR

    frequency_math = create_math_label(
        build_frequency_tex(order, frequency_hz),
        font_size=24,
        max_width=max_width,
        color=component_color,
    )
    component_equation_math = create_math_label(
        build_component_equation_tex(order, amplitude, phase_deg),
        font_size=24,
        max_width=max_width,
        color=component_color,
    )
    total_equation_math = create_math_label(
        build_total_equation_tex(included_orders),
        font_size=19,
        max_width=max_width,
        color=RESULTING_CURRENT_COLOR,
    )
    thd_math = create_math_label(
        build_thd_tex(thd_percent),
        font_size=28,
        max_width=max_width,
    )
    thd_message = Text(
        "Quanto maior o THD,\nmaior a distorção da corrente.",
        font=TEXT_FONT,
        color=MUTED_TEXT_COLOR,
        font_size=18,
        line_spacing=0.72,
    )

    if thd_message.width > max_width:
        thd_message.scale_to_fit_width(max_width)

    info_panel = VGroup(
        frequency_math,
        component_equation_math,
        total_equation_math,
        thd_math,
        thd_message,
    )
    info_panel.arrange(DOWN, aligned_edge=LEFT, buff=0.12)
    return info_panel


def create_info_group(
    order: int,
    frequency_hz: float,
    amplitude: float,
    phase_deg: float,
    included_orders: list[int],
    thd_percent: float,
    max_width: float,
) -> VGroup:
    info_panel = create_info_panel(
        order=order,
        frequency_hz=frequency_hz,
        amplitude=amplitude,
        phase_deg=phase_deg,
        included_orders=included_orders,
        thd_percent=thd_percent,
        max_width=max_width,
    )
    info_card = SurroundingRectangle(
        info_panel,
        buff=0.16,
        corner_radius=0.12,
        color=GRID_COLOR,
        stroke_width=1.2,
    )
    info_card.set_fill("#0E1A2B", opacity=0.45)
    return VGroup(info_card, info_panel)


def create_wave_curve(
    axes: Axes,
    x_values: np.ndarray,
    y_values: np.ndarray,
    color: str,
    stroke_width: float = 4.0,
    opacity: float = 1.0,
) -> VMobject:
    points = []

    for x_value, y_value in zip(x_values, y_values):
        points.append(axes.c2p(float(x_value), float(y_value)))

    curve = VMobject()
    curve.set_points_smoothly(points)
    curve.set_stroke(color=color, width=stroke_width, opacity=opacity)
    return curve


def create_wave_panel(
    title_text: str,
    x_cycles: int,
    y_limit: float,
    width: float,
    height: float,
    show_x_label: bool = True,
    show_y_label: bool = True,
    title_font_size: int = 28,
    axis_label_font_size: int = 22,
    title_color: str = TEXT_COLOR,
) -> tuple[Axes, VGroup]:
    axes = Axes(
        x_range=[0.0, float(x_cycles), 0.5],
        y_range=[-y_limit, y_limit, y_limit / 2.0],
        x_length=width,
        y_length=height,
        tips=False,
        axis_config={
            "color": AXIS_COLOR,
            "include_ticks": False,
            "include_numbers": False,
            "stroke_width": 2.0,
        },
    )

    title = Text(
        title_text,
        font=TEXT_FONT,
        color=title_color,
        font_size=title_font_size,
        weight=BOLD,
    )
    if title.width > width + 0.7:
        title.scale_to_fit_width(width + 0.7)
    title.next_to(axes, UP, buff=0.14)

    panel_elements = [axes, title]

    if show_x_label:
        x_label = create_math_label(r"t/T_1", font_size=axis_label_font_size)
        x_label.next_to(axes, DOWN, buff=0.12)
        panel_elements.append(x_label)

    if show_y_label:
        y_label = create_math_label(r"i\ (\mathrm{pu})", font_size=axis_label_font_size)
        y_label.rotate(PI / 2.0)
        y_label.next_to(axes, LEFT, buff=0.18)
        panel_elements.append(y_label)

    panel = VGroup(*panel_elements)
    return axes, panel


def create_spectrum_panel(
    display_orders: list[int],
    spectrum_percentages: dict[int, float],
    active_order: int | None,
    width: float,
    height: float,
    title_text: str,
    show_axis_labels: bool = True,
    title_font_size: int = 28,
    axis_label_font_size: int = 22,
    title_color: str = TEXT_COLOR,
) -> VGroup:
    axes = Axes(
        x_range=[0.0, float(len(display_orders) + 1), 1.0],
        y_range=[0.0, 110.0, 25.0],
        x_length=width,
        y_length=height,
        tips=False,
        axis_config={
            "color": AXIS_COLOR,
            "include_ticks": False,
            "include_numbers": False,
            "stroke_width": 2.0,
        },
    )

    title = Text(
        title_text,
        font=TEXT_FONT,
        color=title_color,
        font_size=title_font_size,
        weight=BOLD,
    )
    if title.width > width + 0.8:
        title.scale_to_fit_width(width + 0.8)
    title.next_to(axes, UP, buff=0.14)

    reference_group = VGroup()
    for reference_value in [50.0, 100.0]:
        reference_line = DashedLine(
            axes.c2p(0.6, reference_value),
            axes.c2p(float(len(display_orders) + 0.4), reference_value),
            dash_length=0.09,
            color=GRID_COLOR,
            stroke_opacity=0.55,
        )
        reference_label = create_math_label(rf"{reference_value:.0f}\%", font_size=18, color=MUTED_TEXT_COLOR)
        reference_label.move_to(axes.c2p(0.0, reference_value) + LEFT * 0.33)
        reference_group.add(reference_line, reference_label)

    bars = VGroup()
    order_labels = VGroup()
    value_labels = VGroup()
    bar_half_width = 0.28

    index = 0
    while index < len(display_orders):
        order = display_orders[index]
        x_position = float(index + 1)
        value = spectrum_percentages.get(order, 0.0)
        display_value = value
        bar_color = SPECTRUM_HARMONIC_COLOR
        fill_opacity = 0.85

        if order == 1:
            bar_color = SPECTRUM_FUNDAMENTAL_COLOR
        elif active_order is not None and order == active_order:
            bar_color = SPECTRUM_ACTIVE_COLOR
        elif value <= 0.0:
            bar_color = SPECTRUM_INACTIVE_COLOR
            fill_opacity = 0.30
            display_value = 0.8

        left_bottom = axes.c2p(x_position - bar_half_width, 0.0)
        right_bottom = axes.c2p(x_position + bar_half_width, 0.0)
        right_top = axes.c2p(x_position + bar_half_width, display_value)
        left_top = axes.c2p(x_position - bar_half_width, display_value)

        bar = Polygon(
            left_bottom,
            right_bottom,
            right_top,
            left_top,
            color=bar_color,
            stroke_color=bar_color,
            stroke_width=2.0,
            fill_color=bar_color,
            fill_opacity=fill_opacity,
        )

        order_label = create_math_label(str(order), font_size=18)
        order_label.move_to(axes.c2p(x_position, 0.0) + DOWN * 0.32)

        value_label = create_math_label(rf"{value:.0f}\%", font_size=16)
        label_height = value + 8.0
        if label_height > 108.0:
            label_height = 108.0
        if label_height < 8.0:
            label_height = 8.0
        value_label.move_to(axes.c2p(x_position, label_height))

        bars.add(bar)
        order_labels.add(order_label)
        value_labels.add(value_label)
        index = index + 1

    panel_elements = [axes, title, reference_group, bars, order_labels, value_labels]

    if show_axis_labels:
        x_label = create_math_label(r"h", font_size=axis_label_font_size)
        x_label.next_to(axes, DOWN, buff=0.46)

        y_label = create_math_label(r"I_h/I_1\ (\%)", font_size=axis_label_font_size)
        y_label.rotate(PI / 2.0)
        y_label.next_to(axes, LEFT, buff=0.56)

        panel_elements.append(x_label)
        panel_elements.append(y_label)

    return VGroup(*panel_elements)


def create_line_legend_item(text_value: str, color: str, font_size: int = 17) -> VGroup:
    color_line = Line(ORIGIN, RIGHT * 0.38, color=color, stroke_width=6.0)
    label = Text(
        text_value,
        font=TEXT_FONT,
        color=color,
        font_size=font_size,
        weight=BOLD,
    )
    item = VGroup(color_line, label)
    item.arrange(RIGHT, buff=0.12)
    return item


def create_curve_legend() -> VGroup:
    fundamental_item = create_line_legend_item("Fundamental", FUNDAMENTAL_COLOR, font_size=16)
    result_item = create_line_legend_item("Soma resultante", RESULTING_CURRENT_COLOR, font_size=16)
    legend = VGroup(fundamental_item, result_item)
    legend.arrange(RIGHT, buff=0.30)
    return legend


class HarmonicCurrentsScene(Scene):
    def construct(self) -> None:
        self.camera.background_color = DARK_BACKGROUND

        animation_config = HarmonicAnimationConfig()
        animation_config.validate()

        cycle_axis = build_cycle_axis(animation_config)
        fundamental_waveform = compute_waveform_for_order(
            cycle_axis,
            1,
            animation_config.fundamental_amplitude,
            0.0,
        )
        stage_data = build_stage_data(
            animation_config,
            cycle_axis,
            fundamental_waveform,
        )

        harmonic_waveforms = []
        total_waveforms = [fundamental_waveform]
        for stage in stage_data:
            harmonic_waveforms.append(stage.harmonic_waveform)
            total_waveforms.append(stage.total_waveform)

        main_wave_limit = compute_wave_limit(total_waveforms)
        harmonic_wave_limit = compute_wave_limit(harmonic_waveforms)
        display_orders = [1] + list(animation_config.harmonic_orders)
        initial_spectrum = build_spectrum_percentages(animation_config, [], [])

        title = Text(
            animation_config.output_title,
            font=TEXT_FONT,
            color=TEXT_COLOR,
            font_size=52,
            weight=BOLD,
        )
        subtitle = Text(
            "Uma forma de onda distorcida pode ser vista como soma de senoides",
            font=TEXT_FONT,
            color=MUTED_TEXT_COLOR,
            font_size=26,
        )
        intro_group = VGroup(title, subtitle)
        intro_group.arrange(DOWN, buff=0.28)

        self.play(FadeIn(title, shift=UP), FadeIn(subtitle, shift=UP))
        self.wait(animation_config.pause_time)

        corner_title = Text(
            animation_config.output_title,
            font=TEXT_FONT,
            color=TEXT_COLOR,
            font_size=24,
            weight=BOLD,
        )
        corner_title.to_edge(UP, buff=0.10)
        self.play(Transform(title, corner_title), FadeOut(subtitle))

        intro_axes, intro_panel = create_wave_panel(
            title_text="Corrente fundamental",
            x_cycles=animation_config.x_cycles,
            y_limit=main_wave_limit,
            width=8.8,
            height=4.2,
            show_x_label=True,
            show_y_label=True,
            title_font_size=26,
            axis_label_font_size=20,
        )
        intro_panel.move_to(UP * 0.45)

        intro_fundamental_curve = create_wave_curve(
            intro_axes,
            cycle_axis,
            fundamental_waveform,
            color=FUNDAMENTAL_COLOR,
            stroke_width=5.0,
        )

        fundamental_equation = create_math_label(
            r"i_1(t) = I_1 \sin(\omega t)",
            font_size=36,
            color=FUNDAMENTAL_COLOR,
        )
        fundamental_equation.next_to(intro_panel, DOWN, buff=0.34)

        fundamental_note = Text(
            "Senoide pura em 60 Hz",
            font=TEXT_FONT,
            color=MUTED_TEXT_COLOR,
            font_size=25,
        )
        fundamental_note.next_to(fundamental_equation, DOWN, buff=0.18)

        self.play(Create(intro_axes), Create(intro_fundamental_curve), FadeIn(intro_panel[1]))
        if len(intro_panel) > 2:
            self.play(
                FadeIn(intro_panel[2]),
                FadeIn(intro_panel[3]),
                Write(fundamental_equation),
                FadeIn(fundamental_note),
            )
        else:
            self.play(Write(fundamental_equation), FadeIn(fundamental_note))
        self.wait(animation_config.pause_time)

        total_axes, total_panel = create_wave_panel(
            title_text="Fundamental e corrente resultante",
            x_cycles=animation_config.x_cycles,
            y_limit=main_wave_limit,
            width=6.2,
            height=2.3,
            show_x_label=False,
            show_y_label=True,
            title_font_size=22,
            axis_label_font_size=18,
            title_color=TEXT_COLOR,
        )
        total_panel.move_to(LEFT * 3.35 + UP * 1.05)

        detailed_fundamental_curve = create_wave_curve(
            total_axes,
            cycle_axis,
            fundamental_waveform,
            color=FUNDAMENTAL_COLOR,
            stroke_width=3.7,
            opacity=0.70,
        )

        harmonic_axes, harmonic_panel = create_wave_panel(
            title_text="Harmônica atual",
            x_cycles=animation_config.x_cycles,
            y_limit=harmonic_wave_limit,
            width=6.2,
            height=1.35,
            show_x_label=True,
            show_y_label=True,
            title_font_size=22,
            axis_label_font_size=18,
            title_color=CURRENT_HARMONIC_COLOR,
        )
        harmonic_panel.move_to(LEFT * 3.35 + DOWN * 2.15)

        curve_legend = create_curve_legend()
        curve_legend.next_to(total_axes, DOWN, buff=0.14)
        curve_legend.align_to(total_axes, LEFT)
        curve_legend.shift(RIGHT * 0.20)

        spectrum_panel = create_spectrum_panel(
            display_orders=display_orders,
            spectrum_percentages=initial_spectrum,
            active_order=None,
            width=4.0,
            height=2.45,
            title_text="Espectro harmônico",
            show_axis_labels=True,
            title_font_size=22,
            axis_label_font_size=18,
            title_color=TEXT_COLOR,
        )
        spectrum_panel.move_to(RIGHT * 3.55 + UP * 1.00)

        info_group = create_info_group(
            order=1,
            frequency_hz=animation_config.fundamental_frequency_hz,
            amplitude=animation_config.fundamental_amplitude,
            phase_deg=0.0,
            included_orders=[],
            thd_percent=0.0,
            max_width=4.15,
        )
        info_group.next_to(spectrum_panel, DOWN, buff=0.24)
        info_group.align_to(spectrum_panel, LEFT)

        self.play(
            Transform(intro_panel, total_panel),
            Transform(intro_fundamental_curve, detailed_fundamental_curve),
            FadeIn(harmonic_panel),
            FadeIn(spectrum_panel),
            FadeOut(fundamental_equation),
            FadeOut(fundamental_note),
            FadeIn(curve_legend),
            FadeIn(info_group),
        )
        self.wait(animation_config.pause_time * 0.5)

        current_harmonic_curve: VMobject | None = None
        resulting_curve: VMobject | None = None

        for stage in stage_data:
            harmonic_curve_target = create_wave_curve(
                harmonic_axes,
                cycle_axis,
                stage.harmonic_waveform,
                color=CURRENT_HARMONIC_COLOR,
                stroke_width=4.8,
            )

            if current_harmonic_curve is None:
                current_harmonic_curve = harmonic_curve_target
                self.play(
                    Create(current_harmonic_curve),
                    run_time=animation_config.animation_step_time * 0.45,
                )
            else:
                self.play(
                    Transform(current_harmonic_curve, harmonic_curve_target),
                    run_time=animation_config.animation_step_time * 0.45,
                )

            resulting_curve_target = create_wave_curve(
                total_axes,
                cycle_axis,
                stage.total_waveform,
                color=RESULTING_CURRENT_COLOR,
                stroke_width=5.0,
            )

            spectrum_target = create_spectrum_panel(
                display_orders=display_orders,
                spectrum_percentages=stage.spectrum_percentages,
                active_order=stage.order,
                width=4.0,
                height=2.45,
                title_text="Espectro harmônico",
                show_axis_labels=True,
                title_font_size=22,
                axis_label_font_size=18,
                title_color=TEXT_COLOR,
            )
            spectrum_target.move_to(spectrum_panel)

            info_group_target = create_info_group(
                order=stage.order,
                frequency_hz=stage.frequency_hz,
                amplitude=stage.amplitude,
                phase_deg=stage.phase_deg,
                included_orders=stage.included_orders,
                thd_percent=stage.thd_percent,
                max_width=4.15,
            )
            info_group_target.move_to(info_group)
            info_group_target.align_to(info_group, LEFT)

            if resulting_curve is None:
                resulting_curve = resulting_curve_target
                self.play(
                    Create(resulting_curve),
                    Transform(spectrum_panel, spectrum_target),
                    run_time=animation_config.animation_step_time * 0.55,
                )
            else:
                self.play(
                    Transform(resulting_curve, resulting_curve_target),
                    Transform(spectrum_panel, spectrum_target),
                    run_time=animation_config.animation_step_time * 0.55,
                )

            self.play(FadeOut(info_group, shift=UP * 0.03), run_time=0.10)
            self.remove(info_group)
            info_group = info_group_target
            self.add(info_group)
            self.play(FadeIn(info_group, shift=UP * 0.03), run_time=0.10)

            self.wait(animation_config.pause_time * 0.55)

        self.wait(animation_config.pause_time)

        final_pure_axes, final_pure_panel = create_wave_panel(
            title_text="Forma de onda senoidal pura",
            x_cycles=animation_config.x_cycles,
            y_limit=main_wave_limit,
            width=2.85,
            height=1.75,
            show_x_label=False,
            show_y_label=False,
            title_font_size=17,
            title_color=FUNDAMENTAL_COLOR,
        )

        final_pure_curve = create_wave_curve(
            final_pure_axes,
            cycle_axis,
            fundamental_waveform,
            color=FUNDAMENTAL_COLOR,
            stroke_width=4.4,
        )

        final_distorted_axes, final_distorted_panel = create_wave_panel(
            title_text="Forma de onda distorcida final",
            x_cycles=animation_config.x_cycles,
            y_limit=main_wave_limit,
            width=2.85,
            height=1.75,
            show_x_label=False,
            show_y_label=False,
            title_font_size=17,
            title_color=RESULTING_CURRENT_COLOR,
        )

        final_distorted_curve = create_wave_curve(
            final_distorted_axes,
            cycle_axis,
            stage_data[-1].total_waveform,
            color=RESULTING_CURRENT_COLOR,
            stroke_width=4.4,
        )

        final_spectrum_panel = create_spectrum_panel(
            display_orders=display_orders,
            spectrum_percentages=stage_data[-1].spectrum_percentages,
            active_order=None,
            width=3.15,
            height=1.9,
            title_text="Espectro harmônico final",
            show_axis_labels=False,
            title_font_size=17,
            title_color=SPECTRUM_FUNDAMENTAL_COLOR,
        )

        final_pure_group = VGroup(final_pure_panel, final_pure_curve)
        final_distorted_group = VGroup(final_distorted_panel, final_distorted_curve)
        final_layout = VGroup(
            final_pure_group,
            final_distorted_group,
            final_spectrum_panel,
        )
        final_layout.arrange(RIGHT, buff=0.40, aligned_edge=UP)
        final_layout.move_to(UP * 0.55)

        final_message = Text(
            "Harmônicas são componentes senoidais em múltiplos da frequência fundamental.",
            font=TEXT_FONT,
            color=TEXT_COLOR,
            font_size=23,
            line_spacing=0.8,
        )
        final_message.scale_to_fit_width(12.3)
        final_message.to_edge(DOWN, buff=0.42)

        fade_out_targets = [
            intro_panel,
            intro_fundamental_curve,
            harmonic_panel,
            spectrum_panel,
            info_group,
            curve_legend,
            title,
        ]

        if current_harmonic_curve is not None:
            fade_out_targets.append(current_harmonic_curve)

        if resulting_curve is not None:
            fade_out_targets.append(resulting_curve)

        self.play(*[FadeOut(mobject) for mobject in fade_out_targets])
        self.play(
            FadeIn(title),
            FadeIn(final_pure_panel),
            FadeIn(final_distorted_panel),
            FadeIn(final_spectrum_panel),
            Create(final_pure_curve),
            Create(final_distorted_curve),
            Write(final_message),
        )
        self.wait(animation_config.pause_time * 1.5)
