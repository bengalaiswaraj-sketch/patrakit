// patrakit PDF template — renders report data passed via sys.inputs
// SAFETY: all user content comes from JSON data, never inserted as Typst source

#let data = json("data.json")

#let theme = data.at("theme", default: (:))
#let primary-color = rgb(theme.at("primary", default: "#1F4E79"))
#let accent-color = rgb(theme.at("accent", default: "#C55A11"))
#let text-color = rgb(theme.at("text", default: "#1F2328"))
#let bg-color = rgb(theme.at("background", default: "#FFFFFF"))
#let table-header-color = rgb(theme.at("table_header", default: "#1F4E79"))
#let table-header-text = rgb(theme.at("table_header_text", default: "#FFFFFF"))
#let table-stripe-color = rgb(theme.at("table_stripe", default: "#F2F2F2"))

#let header-text = data.at("header", default: none)
#let footer-text = data.at("footer", default: none)

#set page(
  paper: "a4",
  margin: (top: 2.5cm, bottom: 2.5cm, left: 2cm, right: 2cm),
  fill: bg-color,
  header: context {
    if header-text != none {
      align(right, text(size: 8pt, fill: rgb("#888888"))[#header-text])
    }
  },
  footer: context {
    if footer-text != none {
      align(center, text(size: 7pt, fill: rgb("#888888"))[#footer-text])
    } else {
      align(center, text(size: 7pt, fill: rgb("#888888"))[#counter(page).display()])
    }
  },
)

#set text(size: 10pt, fill: text-color)

// Logo
#if data.at("logo", default: none) != none {
  align(right, image(data.logo, width: 3cm))
}

// Title
#align(center)[
  #text(size: 22pt, weight: "bold", fill: primary-color)[#data.title]
]

// Subtitle
#if data.at("subtitle", default: none) != none {
  align(center)[
    #text(size: 13pt, fill: rgb("#666666"))[#data.subtitle]
  ]
  v(0.5cm)
}

#v(0.8cm)

// Blocks
#for block in data.blocks {
  if block.type == "heading" {
    let size = if block.level == 1 { 16pt } else if block.level == 2 { 13pt } else { 11pt }
    v(0.4cm)
    text(size: size, weight: "bold", fill: primary-color)[#block.text]
    v(0.2cm)
    if block.level == 1 {
      line(length: 100%, stroke: 0.5pt + primary-color)
      v(0.2cm)
    }
  } else if block.type == "text" {
    let paragraphs = block.text.split("\n\n")
    for para in paragraphs {
      par[#para.trim()]
      v(0.15cm)
    }
  } else if block.type == "bullet_list" {
    for item in block.items {
      [• #item]
      linebreak()
    }
    v(0.2cm)
  } else if block.type == "kpi_row" {
    let items = block.items
    let count = items.len()
    let col-width = 100% / count
    grid(
      columns: (col-width,) * count,
      gutter: 8pt,
      ..items.map(kpi => {
        align(center, box(
          fill: rgb("#F5F5F5"),
          radius: 4pt,
          inset: 12pt,
          width: 100%,
        )[
          #text(size: 18pt, weight: "bold", fill: primary-color)[#kpi.value]
          #linebreak()
          #text(size: 8pt, fill: rgb("#666666"))[#kpi.label]
        ])
      })
    )
    v(0.3cm)
  } else if block.type == "table" {
    let cols = block.columns
    let rows = block.rows
    let col-count = cols.len()

    table(
      columns: (1fr,) * col-count,
      fill: (_, row) => if row == 0 { table-header-color } else if calc.odd(row) { table-stripe-color } else { bg-color },
      ..cols.map(c => {
        text(weight: "bold", fill: table-header-text, size: 9pt)[#c.at("label", default: c.key)]
      }),
      ..rows.map(r => {
        cols.map(c => {
          text(size: 9pt)[#r.at(c.key, default: "")]
        })
      }).flatten(),
    )
    v(0.3cm)
  } else if block.type == "chart" {
    let svg-path = block.at("svg_path", default: none)
    if svg-path != none {
      align(center, image(svg-path, width: 85%))
    }
    v(0.3cm)
  } else if block.type == "image" {
    let img-path = block.at("path", default: none)
    if img-path != none {
      let w = if block.at("width", default: none) != none {
        block.width * 100%
      } else {
        80%
      }
      align(center, image(img-path, width: w))
      if block.at("caption", default: none) != none {
        align(center, text(size: 8pt, style: "italic", fill: rgb("#666666"))[#block.caption])
      }
    }
    v(0.3cm)
  } else if block.type == "break" {
    pagebreak()
  }
}
