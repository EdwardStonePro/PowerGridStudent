#[derive(PartialEq)]
enum Cell {
    Empty,
    Obstacle,
    Client,
    ElectricalSource,
}

pub struct Terrain {
    grid: Vec<Cell>,
    w: usize,
    source: usize,
}

impl Terrain {
    pub fn parse(input: &str) -> Result<Self, &'static str> {
        let w = input.lines().next().unwrap_or_default().len();
        if w == 0 || input.lines().any(|row| row.len() != w) {
            return Err("expected a nonempty rectangular grid");
        }
        let mut grid = Vec::new();
        let mut source = None;
        for cell in input.lines().flat_map(str::bytes) {
            grid.push(match cell {
                b'~' => Cell::Empty,
                b' ' => Cell::Obstacle,
                b'C' => Cell::Client,
                b'E' if source.is_none() => {
                    source = Some(grid.len());
                    Cell::ElectricalSource
                }
                b'E' => return Err("multiple entries"),
                _ => return Err("unknown cell"),
            });
        }
        Ok(Self {
            grid,
            w,
            source: source.ok_or("missing entry")?,
        })
    }

    fn neighbors(&self, i: usize) -> impl Iterator<Item = usize> {
        let col = i % self.w;
        let up = i.checked_sub(self.w);
        let left = if col > 0 { Some(i - 1) } else { None };
        let right = if col + 1 < self.w { Some(i + 1) } else { None };
        let down = if i + self.w < self.grid.len() {
            Some(i + self.w)
        } else {
            None
        };
        [up, left, right, down].into_iter().flatten()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn edges_do_not_wrap() {
        let map = Terrain::parse("~~E\nC~~").unwrap();
        assert_eq!(map.neighbors(2).collect::<Vec<_>>(), [1, 5]);
        assert_eq!(map.neighbors(3).collect::<Vec<_>>(), [0, 4]);
    }

    #[test]
    fn malformed_grids_are_rejected() {
        for input in ["", "~~", "EE", "E\nCC", "E?"] {
            assert!(Terrain::parse(input).is_err());
        }
    }
}
