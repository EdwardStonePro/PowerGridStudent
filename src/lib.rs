use std::cmp::Reverse;
use std::collections::BinaryHeap;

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

    pub fn network(&self) -> (usize, Vec<(usize, usize)>) {
        let mut distance = vec![usize::MAX; self.grid.len()];
        let mut parent = vec![None; self.grid.len()];
        let mut queue = BinaryHeap::from([Reverse((0, self.source))]);
        distance[self.source] = 0;
        while let Some(Reverse((cost, node))) = queue.pop() {
            if cost != distance[node] {
                continue;
            }
            for next in self.neighbors(node) {
                // On compte par tranches de 500 000 € pour rester sur des entiers.
                let step = if self.grid[next] == Cell::Obstacle {
                    7
                } else {
                    5
                };
                let candidate = cost + step;
                if candidate < distance[next] {
                    distance[next] = candidate;
                    parent[next] = Some(node);
                    queue.push(Reverse((candidate, next)));
                }
            }
        }

        let mut edges = Vec::new();
        for (mut node, cell) in self.grid.iter().enumerate() {
            if *cell == Cell::Client {
                // Si on a déjà pris ce chemin, inutile de le payer deux fois.
                while let Some(previous) = parent[node].take() {
                    edges.push((previous, node));
                    node = previous;
                }
            }
        }
        (self.source, edges)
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
        assert_eq!(map.network().1.len(), 3);
    }

    #[test]
    fn shared_paths_are_used_once() {
        let map = Terrain::parse("E\nC\nC").unwrap();
        assert_eq!(map.network(), (0, vec![(0, 1), (1, 2)]));
        assert_eq!(Terrain::parse("~E").unwrap().network(), (1, vec![]));
    }

    #[test]
    fn obstacle_cost_can_justify_a_detour() {
        let map = Terrain::parse("E      C\n~~~~~~~~").unwrap();
        let (_, edges) = map.network();
        assert_eq!(edges.len(), 9);
        assert!(edges.iter().all(|&(_, i)| map.grid[i] != Cell::Obstacle));
        assert_eq!(Terrain::parse("E C\n~~~").unwrap().network().1.len(), 2);
    }

    #[test]
    fn malformed_grids_are_rejected() {
        for input in ["", "~~", "EE", "E\nCC", "E?"] {
            assert!(Terrain::parse(input).is_err());
        }
    }
}
