"""Command line entry point: `uv run tcattr {fetch,report,oos,indices,forced,figure,deck,all}`."""
import argparse

from .config import OUTPUTS


def main(argv=None):
    p = argparse.ArgumentParser(prog="tcattr")
    sub = p.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch", help="download HURDAT2/ERSSTv5/RONI and build data/processed")
    f.add_argument("--force", action="store_true", help="re-download even if cached")
    for name in ("report", "figure", "oos", "indices", "deck", "all"):
        s = sub.add_parser(name)
        s.add_argument("--source", choices=["rebuilt", "hadisst", "cobe", "legacy"], default="rebuilt")
        s.add_argument("--nboot", type=int, default=2000)
    fo = sub.add_parser("forced", help="forced/internal split of RSST using CMIP6 single-forcing runs")
    fo.add_argument("--model", default="CanESM5")
    fo.add_argument("--source", choices=["rebuilt"], default="rebuilt")
    fo.add_argument("--nboot", type=int, default=1000)
    a = p.parse_args(argv)

    if a.cmd in ("fetch", "all"):
        from .fetch import fetch_all
        print(fetch_all(force=getattr(a, "force", False)))
    if a.cmd in ("report", "all"):
        from .analysis import format_report, key_results
        txt = format_report(key_results(a.source, nboot=a.nboot), a.source)
        OUTPUTS.mkdir(exist_ok=True)
        (OUTPUTS / f"key_results_{a.source}.md").write_text(txt + "\n")
        print(txt)
    if a.cmd in ("oos", "all"):
        from .oos import format_table, run
        txt = format_table(run(a.source, nb=a.nboot), a.source)
        OUTPUTS.mkdir(exist_ok=True)
        (OUTPUTS / f"out_of_sample_{a.source}.md").write_text(txt + "\n")
        print(txt)
    if a.cmd in ("indices", "all"):
        from .indices import format_table, grid
        txt = format_table(grid(a.source, nb=a.nboot), a.source)
        OUTPUTS.mkdir(exist_ok=True)
        (OUTPUTS / f"atlantic_index_variants_{a.source}.md").write_text(txt + "\n")
        print(txt)
    if a.cmd == "forced":
        from . import cmip6, forced
        from .data import load
        res = forced.run_all(a.model, a.source, nb=a.nboot)
        txt = forced.format_report(res, a.model)
        OUTPUTS.mkdir(exist_ok=True)
        (OUTPUTS / f"forced_split_{a.model}.md").write_text(txt + "\n")
        print(txt)
        print(forced.figure(load(a.source)[0], cmip6.load_model(a.model),
                            OUTPUTS / f"fig_forced_{a.model}.png", a.model))
    if a.cmd in ("deck", "all"):
        from .deck import build
        print(build(OUTPUTS / f"Atlantic_TC_attribution_AGU_{a.source}.pptx", a.source, a.nboot))
    if a.cmd in ("figure", "all"):
        from .figure import make
        print(make(OUTPUTS / f"fig_attribution_{a.source}.png", a.source, a.nboot))


if __name__ == "__main__":
    main()
