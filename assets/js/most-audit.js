// Apply the audited corrections without replacing the historical catalogue snapshot.
(() => {
 const audit = {
  "b1422-231": {
    "set": {
      "tags": [
        "QSO",
        "quad",
        "radio",
        "classic",
        "CASTLES",
        "catalogue",
        "CASTLES grade A"
      ],
      "separation_arcsec": 1.288,
      "integrated_catalog_magnitude": {
        "value": 14.81,
        "band": "I",
        "source": "CASTLES summary m_s screening magnitude",
        "source_url": "https://lweb.cfa.harvard.edu/castles/"
      },
      "most_historical_baseline": {
        "separation_arcsec": 1.68,
        "separation_source": "CASTLES summary size estimate",
        "magnitude": {
          "value": 14.81,
          "band": "I",
          "source": "CASTLES summary m_s screening magnitude"
        },
        "magnitude_kind": "integrated_castles_ms",
        "images": "4",
        "plan": "Priority MOST monitoring target: non-cluster-scale quad preferred for additional monitoring; planning block 300 s per epoch in simultaneous channels, with S/N >= 10 required for the faintest monitored image and transit altitude >= 40 deg."
      },
      "min_image_separation_arcsec": 0.499,
      "separation_source": "CASTLES individual system",
      "separation_source_url": "https://lweb.cfa.harvard.edu/castles/Individual/B1422.html",
      "faintest_image_mag": 19.68,
      "faintest_image_mag_band": "F791W",
      "faintest_image_mag_source": "CASTLES individual system",
      "faintest_component": {
        "image": "D",
        "band": "F791W",
        "value": 19.68,
        "error": 0.04,
        "source": "CASTLES individual system",
        "url": "https://lweb.cfa.harvard.edu/castles/Individual/B1422.html"
      },
      "pairwise_astrometry": {
        "max_arcsec": 1.288,
        "min_arcsec": 0.499,
        "source": "CASTLES individual system",
        "url": "https://lweb.cfa.harvard.edu/castles/Individual/B1422.html",
        "note": "D–G 0.252″ (lens galaxy)",
        "note_zh": "D 与透镜星系 G 相距 0.252″"
      },
      "most_partial_screen": {
        "maximum_separation_threshold_arcsec": 1.64,
        "maximum_separation_status": "below_threshold",
        "transit_altitude_threshold_deg": 40,
        "transit_altitude_deg": 74.6,
        "cousins_i_status": "unverified",
        "signal_to_noise_status": "unverified"
      }
    },
    "remove": [
      "most_qso_plan"
    ]
  },
  "gral-j0248-1913": {
    "set": {
      "separation_arcsec": 1.684,
      "faintest_image_mag": 20.66,
      "faintest_image_mag_band": "F814W (AB)",
      "faintest_image_mag_source": "Shajib et al., Tables 4–5",
      "separation_source": "Shajib et al., Tables 4–5",
      "most_historical_baseline": {
        "separation_arcsec": 1.7,
        "separation_source": "Gaia GraL VI Table 1 lists a 1.7 arcsec maximum separation; the previous -18:45 coordinate was a sign/name mismatch and has been corrected to the published +19:13 system.",
        "magnitude": {
          "value": 20.41,
          "band": "Gaia G",
          "source": "Gaia GraL VI catalogue component photometry"
        },
        "magnitude_kind": "legacy_screening",
        "images": "4",
        "plan": "Priority MOST monitoring target: non-cluster-scale quad preferred for additional monitoring; planning block 300 s per epoch in simultaneous channels, with S/N >= 10 required for the faintest monitored image and transit altitude >= 40 deg."
      },
      "min_image_separation_arcsec": 0.845,
      "separation_source_url": "https://arxiv.org/html/1807.09278",
      "faintest_component": {
        "image": "D",
        "band": "F814W (AB)",
        "value": 20.66,
        "error": 0.03,
        "source": "Shajib et al., Tables 4–5",
        "url": "https://arxiv.org/html/1807.09278"
      },
      "pairwise_astrometry": {
        "max_arcsec": 1.684,
        "min_arcsec": 0.845,
        "source": "Shajib et al., Tables 4–5",
        "url": "https://arxiv.org/html/1807.09278",
        "note": "Gaia G: 20.71 is the faintest of three detections, not all four images.",
        "note_zh": "Gaia G=20.71 仅为三个已检出像中最暗的，并非四个像中最暗的。"
      },
      "most_partial_screen": {
        "maximum_separation_threshold_arcsec": 1.64,
        "maximum_separation_status": "passes",
        "transit_altitude_threshold_deg": 40,
        "transit_altitude_deg": 70.9,
        "cousins_i_status": "unverified",
        "signal_to_noise_status": "unverified"
      }
    },
    "remove": [
      "most_qso_plan"
    ]
  },
  "graL-j1651-0417": {
    "set": {
      "separation_arcsec": 10.077,
      "faintest_image_mag": 20.04,
      "faintest_image_mag_band": "Gaia G (Vega)",
      "faintest_image_mag_source": "Gaia GraL VI, Table 5",
      "separation_source": "Gaia GraL VI, Table 5",
      "most_historical_baseline": {
        "separation_arcsec": 10.1,
        "separation_source": "Gaia GraL VI Table 1 lists a 10.1 arcsec maximum separation.",
        "magnitude": {
          "value": 19.6,
          "band": "Gaia G",
          "source": "Gaia GraL VI catalogue component photometry"
        },
        "magnitude_kind": "legacy_screening",
        "images": "4",
        "plan": "Priority MOST monitoring target: non-cluster-scale quad preferred for additional monitoring; planning block 300 s per epoch in simultaneous channels, with S/N >= 10 required for the faintest monitored image and transit altitude >= 40 deg."
      },
      "min_image_separation_arcsec": 4.684,
      "separation_source_url": "https://arxiv.org/html/2012.10051",
      "faintest_component": {
        "image": null,
        "band": "Gaia G (Vega)",
        "value": 20.04,
        "error": null,
        "source": "Gaia GraL VI, Table 5",
        "url": "https://arxiv.org/html/2012.10051"
      },
      "pairwise_astrometry": {
        "max_arcsec": 10.077,
        "min_arcsec": 4.684,
        "source": "Gaia GraL VI, Table 5",
        "url": "https://arxiv.org/html/2012.10051",
        "note": "Faintest of the four Gaia components in Table 5; no HST label assigned.",
        "note_zh": "GraL 表 5 四个 Gaia 分量中最暗的；不对应任何未经核实的 HST 像编号。"
      },
      "most_partial_screen": {
        "maximum_separation_threshold_arcsec": 1.64,
        "maximum_separation_status": "passes",
        "transit_altitude_threshold_deg": 40,
        "transit_altitude_deg": 47.38,
        "cousins_i_status": "unverified",
        "signal_to_noise_status": "unverified"
      }
    },
    "remove": [
      "most_qso_plan"
    ]
  },
  "mg0414-0534": {
    "set": {
      "tags": [
        "QSO",
        "quad",
        "radio",
        "classic",
        "CASTLES",
        "catalogue",
        "CASTLES grade A"
      ],
      "separation_arcsec": 2.127,
      "integrated_catalog_magnitude": {
        "value": 19.62,
        "band": "I",
        "source": "CASTLES summary m_s screening magnitude",
        "source_url": "https://lweb.cfa.harvard.edu/castles/"
      },
      "most_historical_baseline": {
        "separation_arcsec": 2.4,
        "separation_source": "CASTLES summary size estimate",
        "magnitude": {
          "value": 19.62,
          "band": "I",
          "source": "CASTLES summary m_s screening magnitude"
        },
        "magnitude_kind": "integrated_castles_ms",
        "images": "4",
        "plan": "Priority MOST monitoring target: non-cluster-scale quad preferred for additional monitoring; planning block 300 s per epoch in simultaneous channels, with S/N >= 10 required for the faintest monitored image and transit altitude >= 40 deg."
      },
      "min_image_separation_arcsec": 0.415,
      "separation_source": "CASTLES individual system",
      "separation_source_url": "https://lweb.cfa.harvard.edu/castles/Individual/MG0414.html",
      "faintest_image_mag": 22.1,
      "faintest_image_mag_band": "F814W",
      "faintest_image_mag_source": "CASTLES individual system",
      "faintest_component": {
        "image": "C",
        "band": "F814W",
        "value": 22.1,
        "error": 0.07,
        "source": "CASTLES individual system",
        "url": "https://lweb.cfa.harvard.edu/castles/Individual/MG0414.html"
      },
      "pairwise_astrometry": {
        "max_arcsec": 2.127,
        "min_arcsec": 0.415,
        "source": "CASTLES individual system",
        "url": "https://lweb.cfa.harvard.edu/castles/Individual/MG0414.html",
        "note": "A1–A2 are separated by 0.415″.",
        "note_zh": "A1 与 A2 相距 0.415″。"
      },
      "most_partial_screen": {
        "maximum_separation_threshold_arcsec": 1.64,
        "maximum_separation_status": "passes",
        "transit_altitude_threshold_deg": 40,
        "transit_altitude_deg": 57.25,
        "cousins_i_status": "unverified",
        "signal_to_noise_status": "unverified"
      }
    },
    "remove": [
      "most_qso_plan"
    ]
  },
  "ps-j0147-4630": {
    "set": {
      "separation_arcsec": 3.254,
      "faintest_image_mag": 18.21,
      "faintest_image_mag_band": "F814W (AB)",
      "faintest_image_mag_source": "Shajib et al., Tables 4–5",
      "separation_source": "Shajib et al., Tables 4–5",
      "most_historical_baseline": {
        "separation_arcsec": 3.26,
        "separation_source": "Maximum pairwise separation computed from the published A-D relative astrometry.",
        "magnitude": {
          "value": 18.26,
          "band": "Pan-STARRS r",
          "source": "LiOSCo/Pan-STARRS component photometry"
        },
        "magnitude_kind": "legacy_screening",
        "images": "4",
        "plan": "Priority MOST monitoring target: non-cluster-scale quad preferred for additional monitoring; planning block 300 s per epoch in simultaneous channels, with S/N >= 10 required for the faintest monitored image and transit altitude >= 40 deg."
      },
      "min_image_separation_arcsec": 1.241,
      "separation_source_url": "https://arxiv.org/html/1807.09278",
      "faintest_component": {
        "image": "D",
        "band": "F814W (AB)",
        "value": 18.21,
        "error": 0.03,
        "source": "Shajib et al., Tables 4–5",
        "url": "https://arxiv.org/html/1807.09278"
      },
      "pairwise_astrometry": {
        "max_arcsec": 3.254,
        "min_arcsec": 1.241,
        "source": "Shajib et al., Tables 4–5",
        "url": "https://arxiv.org/html/1807.09278",
        "note": "D follows Shajib et al.; the original Pan-STARRS r value is preserved separately.",
        "note_zh": "D 采用 Shajib 等的编号；原 Pan-STARRS r 星等单独保留。"
      },
      "most_partial_screen": {
        "maximum_separation_threshold_arcsec": 1.64,
        "maximum_separation_status": "passes",
        "transit_altitude_threshold_deg": 40,
        "transit_altitude_deg": 81.82,
        "cousins_i_status": "unverified",
        "signal_to_noise_status": "unverified"
      }
    },
    "remove": [
      "most_qso_plan"
    ]
  },
  "rxj0911-0551": {
    "set": {
      "tags": [
        "QSO",
        "CASTLES",
        "catalogue",
        "CASTLES grade A"
      ],
      "separation_arcsec": 3.255,
      "integrated_catalog_magnitude": {
        "value": 17.39,
        "band": "I",
        "source": "CASTLES summary m_s screening magnitude",
        "source_url": "https://lweb.cfa.harvard.edu/castles/"
      },
      "most_historical_baseline": {
        "separation_arcsec": 2.47,
        "separation_source": "CASTLES summary size estimate",
        "magnitude": {
          "value": 17.39,
          "band": "I",
          "source": "CASTLES summary m_s screening magnitude"
        },
        "magnitude_kind": "integrated_castles_ms",
        "images": "4",
        "plan": "Priority MOST monitoring target: non-cluster-scale quad preferred for additional monitoring; planning block 300 s per epoch in simultaneous channels, with S/N >= 10 required for the faintest monitored image and transit altitude >= 40 deg."
      },
      "min_image_separation_arcsec": 0.482,
      "separation_source": "CASTLES individual system",
      "separation_source_url": "https://lweb.cfa.harvard.edu/castles/Individual/RXJ0911.html",
      "faintest_image_mag": 19.66,
      "faintest_image_mag_band": "F814W",
      "faintest_image_mag_source": "CASTLES individual system",
      "faintest_component": {
        "image": "D",
        "band": "F814W",
        "value": 19.66,
        "error": 0.03,
        "source": "CASTLES individual system",
        "url": "https://lweb.cfa.harvard.edu/castles/Individual/RXJ0911.html"
      },
      "pairwise_astrometry": {
        "max_arcsec": 3.255,
        "min_arcsec": 0.482,
        "source": "CASTLES individual system",
        "url": "https://lweb.cfa.harvard.edu/castles/Individual/RXJ0911.html",
        "note": "The widest pair is C–D; A–B are separated by 0.482″.",
        "note_zh": "C–D 为最远像对；A–B 相距 0.482″。"
      },
      "most_partial_screen": {
        "maximum_separation_threshold_arcsec": 1.64,
        "maximum_separation_status": "passes",
        "transit_altitude_threshold_deg": 40,
        "transit_altitude_deg": 57.52,
        "cousins_i_status": "unverified",
        "signal_to_noise_status": "unverified"
      }
    },
    "remove": [
      "most_qso_plan"
    ]
  },
  "sdss-j0924-0219": {
    "set": {
      "separation_arcsec": 1.806,
      "faintest_image_mag": 21.93,
      "faintest_image_mag_band": "F814W",
      "faintest_image_mag_source": "CASTLES individual system",
      "separation_source": "CASTLES individual system",
      "most_historical_baseline": {
        "separation_arcsec": 1.75,
        "separation_source": "CASTLES lists a 1.75 arcsec maximum image separation.",
        "magnitude": {
          "value": 18.18,
          "band": "mag",
          "source": "CASTLES individual-system photometry"
        },
        "magnitude_kind": "legacy_screening",
        "images": "4",
        "plan": "Priority MOST monitoring target: non-cluster-scale quad preferred for additional monitoring; planning block 300 s per epoch in simultaneous channels, with S/N >= 10 required for the faintest monitored image and transit altitude >= 40 deg."
      },
      "min_image_separation_arcsec": 0.685,
      "separation_source_url": "https://lweb.cfa.harvard.edu/castles/Individual/SDSS0924.html",
      "faintest_component": {
        "image": "D",
        "band": "F814W",
        "value": 21.93,
        "error": 0.05,
        "source": "CASTLES individual system",
        "url": "https://lweb.cfa.harvard.edu/castles/Individual/SDSS0924.html"
      },
      "pairwise_astrometry": {
        "max_arcsec": 1.806,
        "min_arcsec": 0.685,
        "source": "CASTLES individual system",
        "url": "https://lweb.cfa.harvard.edu/castles/Individual/SDSS0924.html"
      },
      "most_partial_screen": {
        "maximum_separation_threshold_arcsec": 1.64,
        "maximum_separation_status": "passes",
        "transit_altitude_threshold_deg": 40,
        "transit_altitude_deg": 53.99,
        "cousins_i_status": "unverified",
        "signal_to_noise_status": "unverified"
      }
    },
    "remove": [
      "most_qso_plan"
    ]
  },
  "sdss1406-6126": {
    "set": {
      "subtype": "Doubly imaged quasar",
      "subtype_zh": "双像透镜类星体",
      "images": "2",
      "tags": [
        "QSO",
        "CASTLES",
        "catalogue",
        "CASTLES grade A"
      ],
      "separation_arcsec": 1.976,
      "integrated_catalog_magnitude": {
        "value": 18.88,
        "band": "I",
        "source": "CASTLES summary m_s screening magnitude",
        "source_url": "https://lweb.cfa.harvard.edu/castles/"
      },
      "most_historical_baseline": {
        "separation_arcsec": 1.98,
        "separation_source": "CASTLES summary size estimate",
        "magnitude": {
          "value": 18.88,
          "band": "I",
          "source": "CASTLES summary m_s screening magnitude"
        },
        "magnitude_kind": "integrated_castles_ms",
        "images": "4",
        "plan": "Priority MOST monitoring target: non-cluster-scale quad preferred for additional monitoring; planning block 300 s per epoch in simultaneous channels, with S/N >= 10 required for the faintest monitored image and transit altitude >= 40 deg."
      },
      "min_image_separation_arcsec": 1.976,
      "separation_source": "CASTLES individual system",
      "separation_source_url": "https://lweb.cfa.harvard.edu/castles/Individual/SDSS1406.html",
      "faintest_image_mag": 19.97,
      "faintest_image_mag_source": "CASTLES individual system",
      "faintest_component": {
        "image": "B",
        "band": "I",
        "value": 19.97,
        "error": 0.04,
        "source": "CASTLES individual system",
        "url": "https://lweb.cfa.harvard.edu/castles/Individual/SDSS1406.html"
      },
      "pairwise_astrometry": {
        "max_arcsec": 1.976,
        "min_arcsec": 1.976,
        "source": "CASTLES individual system",
        "url": "https://lweb.cfa.harvard.edu/castles/Individual/SDSS1406.html",
        "note": "Two lensed images; the historical catalogue image count was incorrect.",
        "note_zh": "该系统是双像；历史目录中的像数有误。"
      },
      "most_partial_screen": {
        "maximum_separation_threshold_arcsec": 1.64,
        "maximum_separation_status": "passes",
        "transit_altitude_threshold_deg": 40,
        "transit_altitude_deg": 66.89,
        "cousins_i_status": "unverified",
        "signal_to_noise_status": "unverified"
      }
    },
    "remove": [
      "most_qso_plan"
    ]
  }
};
 window.LENS_SYSTEMS = (window.LENS_SYSTEMS || []).map(original => {
   const row = {...original};
   if (row.faintest_image_mag_source === "CASTLES summary m_s screening magnitude") {
     row.integrated_catalog_magnitude = {value:row.faintest_image_mag,band:row.faintest_image_mag_band,source:row.faintest_image_mag_source,source_url:"https://lweb.cfa.harvard.edu/castles/"};
     delete row.faintest_image_mag;
     delete row.faintest_image_mag_band;
     delete row.faintest_image_mag_source;
   }
   if (Object.hasOwn(audit,row.id)) {
     for (const key of audit[row.id].remove) delete row[key];
     Object.assign(row,audit[row.id].set);
     row.faintest_image_mag = row.faintest_component.value;
     row.faintest_image_mag_band = row.faintest_component.band;
     row.faintest_image_mag_source = row.faintest_component.source;
   }
   return row;
 });
})();
