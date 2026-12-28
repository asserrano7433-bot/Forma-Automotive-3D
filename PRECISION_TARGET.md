# Precision Automotive Edition — acceptance target

The requested target is a neutral gray, opaque vehicle with smooth curved panels, crisp creases, separate detailed wheels and tires, recessed intakes and grilles, defined headlights and windows, mirrors, panel gaps, and reference-specific accessories.

Required pipeline:
1. Multi-photo intake and coverage assessment.
2. Vehicle foreground and component segmentation.
3. Globally optimized camera poses and consistent scale.
4. Multi-view depth and surface fusion.
5. Component-specific geometry and reference-locked refinement.
6. Feature-preserving smoothing and adaptive topology.
7. Closed positive volumes, self-intersection checks and GLB round-trip validation.
8. Neutral clay studio presentation.

Current implementation: primary-image reconstruction, pairwise camera diagnostics, conservative surface repair/refinement, opaque clay export, and integrity audit. Global fusion, component-specific modeling, self-intersection testing and photographic accuracy validation are not implemented. Passing the integrity audit is not evidence of visual fidelity. Never claim unseen surfaces are observed.

## Universal deployment target
Desktop: macOS Intel and ARM, Windows, Linux. Mobile: iOS/iPadOS and Android. Browser: PWA. All share the same geometry acceptance criteria. Mobile and browser may use a remote engine; no remote service or native mobile package exists yet. `forma-hardware` reports desktop PyTorch capabilities, not verified backend acceleration. CPU remains the safe default.
