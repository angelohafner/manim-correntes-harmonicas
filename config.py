from dataclasses import dataclass, field


@dataclass
class HarmonicAnimationConfig:
    fundamental_frequency_hz: float = 60.0
    fundamental_amplitude: float = 1.0
    harmonic_orders: list[int] = field(default_factory=lambda: [3, 5, 7, 11])
    harmonic_amplitudes: list[float] = field(default_factory=lambda: [0.30, 0.20, 0.12, 0.08])
    harmonic_phases_deg: list[float] = field(default_factory=lambda: [0.0, 0.0, 0.0, 0.0])
    x_cycles: int = 2
    samples_per_cycle: int = 500
    animation_step_time: float = 2.0
    pause_time: float = 1.0
    output_title: str = "Correntes Harmônicas"

    def validate(self) -> None:
        order_count = len(self.harmonic_orders)
        amplitude_count = len(self.harmonic_amplitudes)
        phase_count = len(self.harmonic_phases_deg)

        if self.fundamental_frequency_hz <= 0.0:
            raise ValueError("fundamental_frequency_hz must be greater than zero.")

        if self.fundamental_amplitude <= 0.0:
            raise ValueError("fundamental_amplitude must be greater than zero.")

        if self.x_cycles <= 0:
            raise ValueError("x_cycles must be greater than zero.")

        if self.samples_per_cycle < 50:
            raise ValueError("samples_per_cycle must be at least 50.")

        if self.animation_step_time <= 0.0:
            raise ValueError("animation_step_time must be greater than zero.")

        if self.pause_time < 0.0:
            raise ValueError("pause_time must be greater than or equal to zero.")

        if order_count == 0:
            raise ValueError("harmonic_orders must contain at least one value.")

        if order_count != amplitude_count or order_count != phase_count:
            raise ValueError(
                "harmonic_orders, harmonic_amplitudes, and harmonic_phases_deg must have the same length."
            )

        index = 0
        while index < order_count:
            harmonic_order = self.harmonic_orders[index]
            harmonic_amplitude = self.harmonic_amplitudes[index]

            if harmonic_order <= 1:
                raise ValueError("Each harmonic order must be greater than 1.")

            if harmonic_amplitude < 0.0:
                raise ValueError("Each harmonic amplitude must be greater than or equal to zero.")

            index = index + 1
