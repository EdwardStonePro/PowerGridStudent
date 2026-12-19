use powergrid::Terrain;
use std::io;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let terrain = Terrain::parse(&io::read_to_string(io::stdin())?)?;
    let (source, edges) = terrain.network();
    println!("{source}");
    for (from, to) in edges {
        println!("{from} {to}");
    }
    Ok(())
}
