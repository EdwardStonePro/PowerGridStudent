enum Cell {
    Empty,
    Obstacle,
    Client,
    ElectricalSource
}

struct Terrain{
    grid : Vec<Cell>,
    w : usize,
}
