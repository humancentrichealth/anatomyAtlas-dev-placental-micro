# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Wave 65 placental cotyledon, adapted from the Wave 59 DIG-ENTERIC author."""
from datetime import datetime,timezone
from hashlib import sha256
from math import cos,pi,sin,sqrt,exp
from pathlib import Path
from shutil import copyfile
from struct import unpack_from
from time import sleep
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict, deque, Counter
from itertools import product
from sculpt import PLANES, REFERENCES, SOURCES, exterior, maternal_chamber, villous_tree, fetal_capillary
import io,json,os,subprocess,re,sys

HERE = Path(__file__).resolve().parent
SYNTH = Path(r"C:\github\synth\target-prod\debug\synth.exe")
SYNTH_SHA = "8f482ddbda9bf10644d927b88e6f6a25159f6f4ace2f8bcd087a06382a177e04"
JOB = "DEV-PLACENTAL-MICRO"
PRODUCER = "w65-p4-placental-chorionic-villus"
NS = "https://schema.qualiadb.org/medical-atlas#"
ASSET_IRI = "urn:qualia:anatomy:medical-atlas:development:placenta:maternal-fetal-kotyledon-chorionic-stem-villus-syncytiotrophoblast-and-intervillous-space:r2"
SLUG = ASSET_IRI.split(":")[-2]
RUN = os.environ.get("PLACENTA_CANDIDATE", "canonical")
ATTACH = os.environ.get("PLACENTA_ATTACHMENT", "1")=="1"
WALL = ASSET_IRI + "#cotyledon-and-villous-tissue"
RIGHTS = "Copyright (c) 2026 Timothy Charles Holborn"
LICENSE = "CC BY-NC-ND 4.0"
LICENSE_IRI = "https://creativecommons.org/licenses/by-nc-nd/4.0/"
HEADER = f"# {RIGHTS}\n# {LICENSE} {LICENSE_IRI}\n"
VAULT_FMA = Path(r"C:\github\ontology\biomedical\FMA\fma.q42")
VAULT_UBERON = Path(r"C:\github\ontology\biomedical\uberon\uberon.q42")
NAMED_CAVITY_FRAGMENTS = ("#maternal-intervillous-blood-space-lumen", "#fetal-chorionic-villous-capillary-lumen")
CAVITIES = [ASSET_IRI+part for part in NAMED_CAVITY_FRAGMENTS]
OVERLAY_INPUTS = (
    ("source.vibe","vibe","authoring/source.vibe"), ("element.n3","n3","semantics/element.n3"),
    ("element.q42","q42","semantics/element.q42"), (f"{SLUG}.q42","q42",f"semantics/{SLUG}.q42"),
    ("element.shacl.ttl","ttl","semantics/element.shacl.ttl"), ("element.shex","shex","semantics/element.shex"),
    ("partonomy-rules.n3","n3","semantics/partonomy-rules.n3"), ("rights/authorship.n3","n3","rights/authorship.n3"),
    ("manifest.q42.yaml","yaml","manifest.q42.yaml"), ("species.md","md","species.md"),
)
def heartbeat():
    folder = HERE / RUN
    folder.mkdir(parents=True,exist_ok=True)
    (folder/"heartbeat.txt").write_text(HEADER+datetime.now(timezone.utc).isoformat()+"\n",encoding="utf-8")

def package_dir():
    return HERE/RUN

def assemble_vibe(name, keys):
    parts = ",".join(f'{{key: "{key}", mesh: {key}}}' for key in keys)
    return f'let {name} = capability.invoke("hypermedia.manifold.sweep_assembly_profile", {{title: "{name}", parts: [{parts}]}});'

def compile_mesh(variable, mesh, entity):
    return f'let {variable} = capability.invoke("hypermedia.manifold.compile_10d", {{mesh: {mesh}, entity_iri: "{ASSET_IRI}#{entity}"}});'

def file_bank(rows, entries):
    return "\n".join(rows) + "\nlet mut asset = {files: [\n" + ",\n".join(
        f'{{key: "{key}", resource: {handle}}}' for key,handle in entries.items()
    ) + "\n]};\n"

def preflight(vibe):
    forbidden = r'seal_leaf_assembly_10d|compile_vertebrate_anatomy_10d|import_mesh|fovea_cutter|op\s*:\s*"union"|scale\s*:\s*\[\s*-1'
    if re.search(forbidden,vibe) or re.search(r'anatomy-wave65-[^/"]*\.q42',vibe):
        raise ValueError("Generated Vibe failed native operation and locality preflight")

# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
from attachment import BASE_Y, ROOF_Y, anchored_villus, maternal_bowl, stem_axis

def attached_loft(name, rings, caps=True, samples=2):
    return (f'let {name} = capability.invoke("hypermedia.manifold.loft", '
            f'{{sections: [{vibe_sections(rings)}], interpolation: "cubic", samples: {samples}, '
            f'caps: {str(caps).lower()}}});')

def attached_sculpt_vibe():
    villus=anchored_villus()
    rows=[HEADER.replace("# ","// "), 'requires [capability("capability.invoke")];']
    rows.extend((
        attached_loft("cotyledon_solid",exterior()),
        attached_loft("chamber_open",maternal_bowl(),False),
        attached_loft("villus_inward",list(reversed(villus)),False),
        attached_loft("villous_tree",villus),
        attached_loft("fetal_cutter",fetal_capillary()),
        assemble_vibe("chamber_joined",("chamber_open","villus_inward")),
        'let maternal_chamber = capability.invoke("hypermedia.manifold.realize_instances", {instances: {prototype: chamber_joined.mesh, points: [[0,0,0]]}});',
        difference_invoke("chamber_wall","cotyledon_solid","maternal_chamber"),
        difference_invoke("wall_mesh","chamber_wall","fetal_cutter"),
        difference_invoke("villous_wall","villous_tree","fetal_cutter"),
    ))
    return "\n".join(rows)

def attachment_probe():
    rows=[attached_sculpt_vibe()]
    entries={}
    for i,mesh in enumerate(("wall_mesh","maternal_chamber","villous_wall","fetal_cutter","chamber_open")):
        rows.append(compile_mesh(f"leaf_{i}",mesh,mesh.replace("_","-")))
        entries[mesh.replace("_","-")+".10d"]=f"leaf_{i}"
    return file_bank(rows,entries)


def sculpt_vibe(supplement=False):
    if ATTACH:
        return attached_sculpt_vibe()
    rows=[HEADER.replace("# ","// "), 'requires [capability("capability.invoke")];']
    records={"cotyledon_solid":exterior(),"maternal_chamber":maternal_chamber(),
             "villous_tree":villous_tree(),"fetal_cutter":fetal_capillary()}
    rows.extend(loft_invoke(key,vibe_sections(rings)) for key,rings in records.items())
    rows.extend([difference_invoke("chamber_wall","cotyledon_solid","maternal_chamber"),
                 difference_invoke("villous_wall","villous_tree","fetal_cutter"),
                 assemble_vibe("full_wall",("chamber_wall","villous_wall")),
                 'let wall_mesh = capability.invoke("hypermedia.manifold.realize_instances", {instances: {prototype: full_wall.mesh, points: [[0,0,0]]}});'])
    return "\n".join(rows)

def seal_invoke(name,lumen_iri,idx):
    resolution=56 if idx==0 else 48
    mesh="registered_villous_wall" if idx==2 else "wall_mesh"
    return f"""let {name} = capability.invoke("hypermedia.manifold.seal_sdf_brick_10d", {{
    mesh: {mesh}, entity_iri: "{ASSET_IRI}", wall_iri: "{WALL}", lumen_iri: "{lumen_iri}",
    resolution: {resolution}, padding: 0.003, narrow_band_voxels: 4.0
}});"""

def overlay_vibe(index=None):
    rows=[sculpt_vibe()]
    entries={}
    if index is None:
        meshes={"wall_mesh":"anatomy","chamber_wall":"cotyledon-wall",
                "villous_wall":"villous-wall","maternal_chamber":"maternal-blood-cast","fetal_cutter":"fetal-capillary-cast"}
        for i,(mesh,out) in enumerate(meshes.items()):
            rows.append(compile_mesh(f"leaf_{i}",mesh,out))
            entries[f"{out}.10d"]=f"leaf_{i}"
    else:
        name=NAMED_CAVITY_FRAGMENTS[min(1,index)][1:]
        if index==1: name="full-wall-"+name
        if index==2:
            rows.append('let registered_villous_wall = capability.invoke("hypermedia.manifold.realize_instances", {instances: {prototype: villous_wall, points: [[0,0,0]]}});')
        rows.append(seal_invoke("sealed",CAVITIES[min(1,index)],index))
        entries.update({f"{name}.10d":"sealed.asset",f"{name}.sdfb":"sealed.field"})
        for i,(key,plane,cavity,_) in enumerate(PLANES):
            if cavity != min(1,index):
                continue
            key=key if index!=1 else "full-wall-"+key
            rows.append(f"""let cut_{i} = capability.invoke("hypermedia.manifold.configure_interactive_cutaway", {{
              source: sealed.asset, plane_abcd: [{",".join(map(fmt,plane))}] }});""")
            section_dir="diagnostics" if index==1 else "sections"
            entries[f"{section_dir}/{key}.json"]=f"cut_{i}.descriptor"
        if index==0:
            irises=[ASSET_IRI+"#uteroplacental-reference",*CAVITIES,
                    *(ASSET_IRI+"#"+part for part in ("basal-decidua","chorionic-plate","villous-tree","syncytiotrophoblast"))]
            joints=[]
            for i,iri in enumerate(irises):
                parent="parent: 0," if i else ""
                joints.append(f"""{{iri: "{iri}", {parent} swing_twist_rad: [0,0,0,0],
                solver_regime: 0, cortical_bmd_mg_cm3: 0, trabecular_bv_tv: 0, bone_length_m: 0.010,
                segment_mass_kg: 0.0001, epistemic_tier: 6, observation_method: 0, confidence_q8: 170,
                flags: 0, provenance_assertion_idx: 0}}""")
            rows.append('let rigged = capability.invoke("hypermedia.kinetics.compile_skl2_rig", '
                        '{source: sealed.asset, joints: ['+",".join(joints)+']});')
            entries.update({f"{SLUG}.10d":"rigged.container_10d",f"{SLUG}.sdfb":"sealed.field"})
    vibe=file_bank(rows,entries)
    preflight(vibe)
    return vibe,entries

def probe():
    folder=package_dir()/"geometry-probe"
    vibe,_=overlay_vibe()
    export=run_native_source(folder,vibe)
    for key in ("villous-wall","anatomy","maternal-blood-cast","fetal-capillary-cast"):
        out=folder/(key+"-preview")
        if not out.exists():
            native(folder,["preview","--asset",export/f"{key}.10d","--out",out],folder/f"{key}-preview.log",timeout=900,gpu=True)


def run_native_source(folder,vibe):
    write_text(folder/"source.vibe",vibe)
    preflight((folder/"source.vibe").read_text(encoding="utf-8"))
    hmc = folder/"source-leaf.hmc"
    if not hmc.exists():
        native(folder,["produce","--profile","files","--quality-profile","production16",
            "--source",folder/"source.vibe","--out",hmc,"--export-dir",folder/"export"],
            folder/"produce.log")
    return folder/"export"

def sha(path):
    return sha256(Path(path).read_bytes()).hexdigest()

def pin(path, expected=None):
    actual = sha(path)
    if expected and actual != expected:
        raise SystemExit(f"digest mismatch {path}\n expected {expected}\n actual   {actual}")
    return {"path": Path(path).as_posix(), "sha256": actual, "bytes": Path(path).stat().st_size}

def write_text(path, text, overwrite=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        prior = path.read_text(encoding="utf-8")
        if prior != text and not overwrite:
            raise SystemExit(f"refusing to overwrite differing {path}")
        if prior == text:
            return pin(path)
    path.write_text(text, encoding="utf-8", newline="\n")
    return pin(path)

def write_json(path, doc, overwrite=False):
    return write_text(path, json.dumps(doc, indent=2, ensure_ascii=False) + "\n", overwrite=overwrite)

def fmt(value):
    text = f"{value:.9f}".rstrip("0").rstrip(".")
    if text == "-0":
        return "0"
    return text

def vibe_sections(rings):
    rows = []
    for ring_pts in rings:
        body = ",".join("[" + ",".join(fmt(axis) for axis in point) + "]" for point in ring_pts)
        rows.append("[" + body + "]")
    return ",\n".join(rows)

def loft_invoke(name, sections, interpolation="cubic"):
    return f"""let {name} = capability.invoke("hypermedia.manifold.loft", {{
    sections: [
{sections}
    ],
    interpolation: "{interpolation}",
    samples: 2,
    caps: true
}});"""

def difference_invoke(name, a, b):
    return f"""let {name} = capability.invoke("hypermedia.manifold.boolean_3d", {{
    a: {a}, b: {b}, op: "difference"
}});"""

def identity_from_10d(path):
    data = Path(path).read_bytes()
    if data[:6] != b"10d\0\2\0":
        raise SystemExit(f"not a v2 10d: {path}")
    table, count = unpack_from("<II", data, 56)
    sections = {}
    for j in range(count):
        row = table + 24 * j
        kind = data[row]
        offset, size = unpack_from("<II", data, row + 4)
        sections[kind] = data[offset : offset + size]
    mid = sections.get(15, b"")
    fields = {}
    for j in range(112, len(mid), 48):
        kind = unpack_from("<H", mid, j + 8)[0]
        section = unpack_from("<I", mid, j + 20)[0]
        offset, size = unpack_from("<QQ", mid, j + 28)
        fields.setdefault(kind, []).append(sections.get(section, b"")[offset : offset + size])
    holo = fields.get(0x306, [b""])[0]
    sdfb = fields.get(0x307, [b""])[0]
    cbld = fields.get(0x305, [b""])[0]
    mesh = sections.get(1, b"")
    mesh_vertices = unpack_from("<I", mesh, 4)[0] if len(mesh) >= 12 else 0
    mesh_triangles = unpack_from("<I", mesh, 8)[0] if len(mesh) >= 12 else 0
    blob = data
    return {
        "sha256": sha256(data).hexdigest(),
        "archetype_entity_id": mid[16:32].hex() if len(mid) >= 32 else None,
        "bytes": len(data),
        "typed": {f"0x{kind:03x}": len(payloads) for kind, payloads in sorted(fields.items())},
        "section_types": {f"0x{kind:02x}": len(payload) for kind, payload in sorted(sections.items())},
        "has_sdfb": 0x307 in fields or 24 in sections,
        "has_holo": 0x306 in fields and holo[:4] == b"HOLO",
        "has_cbld": 0x305 in fields,
        "has_aref": 0x301 in fields,
        "has_iovr": 0x302 in fields,
        "has_inst": 0x303 in fields,
        "has_skl2": 0x10 in sections,
        "holo_magic": holo[:4].decode("ascii", errors="replace") if holo else None,
        "sdfb_magic": sdfb[:4].decode("ascii", errors="replace") if sdfb else (
            sections.get(24, b"")[:4].decode("ascii", errors="replace") if 24 in sections else None
        ),
        "cbld_magic": cbld[:4].decode("ascii", errors="replace") if cbld else None,
        "inline_mesh": 1 in sections,
        "mesh_vertex_count": mesh_vertices,
        "mesh_triangle_count": mesh_triangles,
    }

def gpu_busy(text):
    lowered = (text or "").lower()
    return any(
        token in lowered
        for token in (
            "gpu busy",
            "gpu is busy",
            "device busy",
            "resource busy",
            "slot busy",
            "in use by another",
            "vk_error_device_lost",
            "vk_not_ready",
            "failed to create device",
            "queue is busy",
        )
    )

def native(cwd, args, log=None, timeout=3600, check=True, gpu=False):
    heartbeat()
    if sha(SYNTH) != SYNTH_SHA:
        raise SystemExit("synth.exe digest is not 0.0.41.21")
    env = os.environ.copy()
    env["SYNTH_INPUT_ROOT"] = r"C:\github"
    env["SYNTH_OUTPUT_ROOT"] = str(HERE)
    command = [str(SYNTH), *map(str, args)]
    delays = (0, 120, 180) if gpu else (0,)
    last = None
    for attempt, delay in enumerate(delays):
        heartbeat()
        if delay:
            sleep(delay)
        if log is None:
            result = subprocess.run(
                command, cwd=cwd, env=env, timeout=timeout, capture_output=True, encoding="utf-8"
            )
            text = (result.stdout or "") + "\n" + (result.stderr or "")
        else:
            log.parent.mkdir(parents=True, exist_ok=True)
            mode = "wb" if attempt == 0 else "ab"
            with log.open(mode) as handle:
                if attempt:
                    handle.write(f"\n--- GPU retry after {delay}s ---\n".encode("utf-8"))
                result = subprocess.run(
                    command, cwd=cwd, env=env, timeout=timeout, stdout=handle, stderr=subprocess.STDOUT
                )
            text = log.read_text(encoding="utf-8", errors="replace") if result.returncode else ""
        last = result
        if result.returncode == 0:
            return result
        if not gpu or not gpu_busy(text) or attempt == len(delays) - 1:
            if check:
                raise subprocess.CalledProcessError(result.returncode, command, output=text)
            return result
    return last

def vault_po(vault, iri):
    query = f"SELECT ?p ?o WHERE {{ <{iri}> ?p ?o }}"
    raw = native(HERE, ["sparql", "--vault", vault, "--query", query, "--format", "json", "--limit", "24"])
    facts = json.loads(raw.stdout)
    bindings = facts.get("bindings", [])
    labels = []
    for row in bindings:
        pred = str(row.get("?p", ""))
        obj = str(row.get("?o", "")).removesuffix("@en")
        if (
            pred.endswith("#label")
            or pred.endswith("/label")
            or pred.endswith("preferred_name")
            or pred.endswith("synonym")
            or pred.endswith("hasExactSynonym")
        ):
            labels.append(obj)
    return {
        "vault": pin(vault),
        "iri": iri,
        "predicateObjectKeys": ["?p", "?o"],
        "returned": facts.get("returned", len(bindings)),
        "labels": labels,
        "sample": bindings[:6],
    }

def read_label(vault, iri, label):
    query = ("SELECT ?p ?label WHERE { "
             f"<{iri}> ?p ?label }}")
    result = native(HERE,["sparql","--vault",vault,"--query",query,"--format","json","--limit",180])
    bindings = json.loads(result.stdout).get("bindings",[])
    labels = [str(row["?label"]).removesuffix("@en") for row in bindings
              if str(row.get("?p","")).endswith(("#label","preferred_name","hasExactSynonym"))]
    if label.casefold() not in {x.casefold() for x in labels}:
        raise ValueError(f"Missing {label} at {iri}: {labels}")
    return {"vault":pin(vault),"iri":iri,"requiredLabel":label,"returnedLabels":labels}

def confirm_identity():
    return [read_label(vault,iri,label) for key,fma,fl,uberon,ul in REFERENCES
            for vault,iri,label in (
                (VAULT_FMA,f"http://purl.org/sig/ont/fma/fma{fma}",fl),
                (VAULT_UBERON,f"http://purl.obolibrary.org/obo/UBERON_{uberon}",ul),
            )]

def rdf_header():
    return HEADER + f"""@prefix a: <{NS}> .
@prefix dct: <http://purl.org/dc/terms/> .
@prefix fma: <http://purl.org/sig/ont/fma/> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
"""

# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
PARTONOMY = (
    ("basal-decidua","BasalDecidua","cotyledon-and-villous-tissue"),
    ("chorionic-plate","ChorionicPlate","cotyledon-and-villous-tissue"),
    ("villous-tree","VillousTree","chorionic-plate"),
    ("chorionic-stem-villus","ChorionicStemVillus","villous-tree"),
    ("intermediate-villi","IntermediateVilli","chorionic-stem-villus"),
    ("terminal-villi","TerminalVilli","intermediate-villi"),
    ("anchoring-villus","AnchoringVillus","chorionic-stem-villus"),
    ("syncytiotrophoblast","SyncytiotrophoblastInterface","terminal-villi"),
    ("spiral-artery-inflow","MaternalSpiralArteryCrop","basal-decidua"),
)
LOCAL_REASON = ("The exact axial plane intersects fetal capillary and the maternal space surrounding "
                "the same villus. Keep that plane with a same-frame isolated villous tissue field for the fetal pick.")
MODEL_LIMIT = ("Composite illustrative specimen with nonuniform magnification and analytical crop caps. "
               "The native closed tissue has a continuous anchoring villus at the basal decidual surface and a shared chorionic-plate origin. "
               "Syncytiotrophoblast is represented by the blood-facing terminal and floating villous surface, "
               "with no resolved cell or membrane thickness. The fetal cavity is a short capped segment. "
               "Spiral inlet and intervillous space share the maternal cavity. The model does not infer donor data, "
               "exchange rate or hemodynamics.")

def overlay_n3():
    lines=[
        rdf_header(),
        f'<{ASSET_IRI}> a a:PlacentalCotyledonTeachingModel ; a:atlasJob "{JOB}" ; '
        f'a:wallSurface <{WALL}> ; a:lumenCavity <{CAVITIES[0]}>, <{CAVITIES[1]}> ; '
        f'a:frame "x transverse, +y fetal/chorionic, +z anterior teaching diagram; metres" ; '
        f'a:modelScope {json.dumps(MODEL_LIMIT)} ; dct:rights "{RIGHTS}" ; dct:license <{LICENSE_IRI}> .',
        f'<{WALL}> a a:UteroplacentalTissue ; a:partOf <{ASSET_IRI}> .',
        f'<{ASSET_IRI}#uteroplacental-reference> a a:RegistrationFrame ; a:partOf <{ASSET_IRI}> .',
        f'<{CAVITIES[0]}> a a:MaternalBloodRegion ; a:partOf <{ASSET_IRI}> ; '
        f'a:receivesInflowFrom <{ASSET_IRI}#spiral-artery-inflow> ; a:outside <{ASSET_IRI}#villous-tree> .',
        f'<{CAVITIES[1]}> a a:FetalBloodRegion ; a:partOf <{ASSET_IRI}> ; '
        f'fma:contained_in <{ASSET_IRI}#terminal-villi> ; a:separateFrom <{CAVITIES[0]}> .',
        f'<{ASSET_IRI}#anchoring-villus> a:attachesTo <{ASSET_IRI}#basal-decidua> .',
        f'<{ASSET_IRI}#chorionic-stem-villus> a:originatesAt <{ASSET_IRI}#chorionic-plate> .',
        f'<{ASSET_IRI}#syncytiotrophoblast> a:faces <{CAVITIES[0]}> ; a:barrierFor <{CAVITIES[1]}> .',
    ]
    for name,kind,parent in PARTONOMY:
        lines.append(f'<{ASSET_IRI}#{name}> a a:{kind} ; a:partOf <{ASSET_IRI}#{parent}> .')
    for part,fma,_,uberon,_ in REFERENCES:
        subject={"placenta":ASSET_IRI,"chorionic-villus":ASSET_IRI+"#chorionic-stem-villus",
                 "decidua-basalis":ASSET_IRI+"#basal-decidua"}[part]
        lines.append(f'<{subject}> a:fmaClass <http://purl.org/sig/ont/fma/fma{fma}> ; '
                     f'a:uberonClass <http://purl.obolibrary.org/obo/UBERON_{uberon}> .')
    for key,plane,cavity,label in PLANES:
        reason=LOCAL_REASON if cavity else "Exact cardinal station through the named maternal landmark."
        lines.append(f'<{ASSET_IRI}#section-{key}> a a:NamedSection ; a:partOf <{ASSET_IRI}> ; '
                     f'a:sectionKey "{key}" ; a:rosterSection "{key}" ; a:displayLabel "{label}" ; '
                     f'a:plane "{",".join(map(fmt,plane))}" ; a:normalOffsetM "{fmt(plane[3])}" ; a:planeAngleDegrees 0 ; '
                     f'a:planeReason {json.dumps(reason)} ; a:sectionLumen <{CAVITIES[cavity]}> ; '
                     f'a:cutSource "outputs/{NAMED_CAVITY_FRAGMENTS[cavity][1:]}.10d" .')
    for key,y in (("basal-decidua",BASE_Y),("chorionic-plate",ROOF_Y)):
        lines.append(f'<{ASSET_IRI}#{key}> a:attachmentSeamYMetres "{.001*y:.4f}" ; '
                     f'a:attachmentSeamEdgeCount 88 ; a:attachmentSeamRadiusMetres 0.0038 .')
    lines.append(f'<{ASSET_IRI}#section-axial-terminal-villi> a:hasMixedFullWallControl '
                 f'<{ASSET_IRI}#control-full-wall-axial-terminal-villi> .')
    lines.append(f'<{ASSET_IRI}#control-full-wall-axial-terminal-villi> a a:ComparativeSection ; '
                 f'a:controlFor <{ASSET_IRI}#section-axial-terminal-villi> ; '
                 f'a:descriptorKey "outputs/diagnostics/full-wall-axial-terminal-villi.json" ; a:acceptedForRoster false ; '
                 f'a:cutSource "outputs/full-wall-{NAMED_CAVITY_FRAGMENTS[1][1:]}.10d" .')
    for url,year,description in SOURCES:
        lines.append(f'<{ASSET_IRI}> dct:source <{url}> . <{url}> dct:date "{year}" ; dct:description {json.dumps(description)} .')
    return "\n".join(lines)+"\n"

def overlay_shacl():
    return rdf_header()+f"""@prefix sh: <http://www.w3.org/ns/shacl#> .
a:CotyledonShape a sh:NodeShape ; sh:targetNode <{ASSET_IRI}> ; sh:property a:CotyledonLumenProperty .
a:CotyledonLumenProperty a sh:PropertyShape ; sh:path a:lumenCavity ; sh:minCount 2 ; sh:maxCount 2 ; sh:nodeKind sh:IRI .
a:MaternalShape a sh:NodeShape ; sh:targetNode <{CAVITIES[0]}> ; sh:property a:MaternalInflowProperty .
a:MaternalInflowProperty a sh:PropertyShape ; sh:path a:receivesInflowFrom ; sh:minCount 1 ; sh:maxCount 1 ; sh:nodeKind sh:IRI .
a:FetalShape a sh:NodeShape ; sh:targetNode <{CAVITIES[1]}> ; sh:property a:FetalContainmentProperty .
a:FetalContainmentProperty a sh:PropertyShape ; sh:path fma:contained_in ; sh:minCount 1 ; sh:maxCount 1 ; sh:nodeKind sh:IRI .
a:CutShape a sh:NodeShape ; sh:targetClass a:NamedSection ; sh:property a:CutLumenProperty, a:CutPlaneProperty .
a:CutLumenProperty a sh:PropertyShape ; sh:path a:sectionLumen ; sh:minCount 1 ; sh:maxCount 1 ; sh:nodeKind sh:IRI .
a:CutPlaneProperty a sh:PropertyShape ; sh:path a:plane ; sh:minCount 1 ; sh:maxCount 1 .
"""

def overlay_shex():
    return HEADER+f"""PREFIX a: <{NS}>
PREFIX fma: <http://purl.org/sig/ont/fma/>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
<MaternalRegion> {{ a:receivesInflowFrom IRI ; a:outside IRI }}
<FetalRegion> {{ fma:contained_in IRI ; a:separateFrom @<MaternalRegion> }}
<NamedCut> {{ a:sectionKey xsd:string ; a:plane xsd:string ; a:sectionLumen @<MaternalRegion> OR @<FetalRegion> }}
"""

def overlay_rules():
    return rdf_header()+"""@prefix log: <http://www.w3.org/2000/10/swap/log#> .
{ ?a a:partOf ?b . ?b a:partOf ?c . } => { ?a a:partOf ?c . } .
{ ?a fma:contained_in ?b . ?b a:partOf ?c . } => { ?a fma:contained_in ?c . } .
{ ?maternal a:receivesInflowFrom ?inlet . } => { ?inlet a:opensInto ?maternal . } .
"""

def overlay_manifest():
    section_rows=[]
    for key,plane,cavity,label in PLANES:
        reason=LOCAL_REASON if cavity else "Exact cardinal station through the named maternal landmark."
        section_rows.extend((f"  - key: {key}", f"    rosterSection: {key}",
                             f'    label: "{label}"', f"    plane: [{','.join(map(fmt,plane))}]",
                             f'    cavity: "{CAVITIES[cavity]}"', f"    normalOffsetM: {fmt(plane[3])}",
                             "    angleDegrees: 0", f"    reason: {reason}",
                             f"    source: outputs/{NAMED_CAVITY_FRAGMENTS[cavity][1:]}.10d"))
    return HEADER+f"""schema: yaml-ld-q42/v2
assetId: "{ASSET_IRI}"
asset_id: "{ASSET_IRI}"
jobId: {JOB}
type: HumanAnatomy
status: engineering-candidate
qualityProfile: production16
frame:
  unit: metre
  axes: [transverse, fetal-chorionic, anterior-model-view]
  scale: enlarged independent teaching scales
attachmentSeams:
  basalDecidua:
    planeYM: -0.0218
    ringRadiusM: 0.0038
    sharedEdges: 88
  chorionicPlate:
    planeYM: 0.0253
    ringRadiusM: 0.0038
    sharedEdges: 88
asset:
  geometry: {SLUG}.10d
  field: {SLUG}.sdfb
  semantics: semantics/element.q42
hmc:
  geometry: outputs/{SLUG}.10d
  field: outputs/{SLUG}.sdfb
  semanticVault: outputs/semantics/{SLUG}.q42
  dissection: outputs/dissection
sections:
{chr(10).join(section_rows)}
sectionControls:
  axial-terminal-villi:
    descriptor: outputs/diagnostics/full-wall-axial-terminal-villi.json
    acceptedForRoster: false
    scope: diagnostic mixed native contour with maternal and fetal positives
strata:
  L0: Signed distance of the registered local tissue model
  L1: Static SKL2 uteroplacental registration
  L2: Maternal blood chamber and separated fetal capillary
  L3: Outside geometric scope
  L4: Chorionic villous branching and syncytiotrophoblast exchange interface
  L5: Outside local cotyledon scope
  L6: L6QuantumPhysics
  L6QuantumPhysics: Outside geometric scope
rights:
  copyright: {RIGHTS}
  license: {LICENSE}
  licenseIri: {LICENSE_IRI}
"""

def overlay_species():
    sources="\n".join(f"- {year}. {description} <{url}>" for url,year,description in SOURCES)
    return HEADER+f"""
# Placental cotyledon, chorionic villi and exchange interface

{MODEL_LIMIT}

Reported terminal villous capillaries are on the order of 10–20 µm. A
published stereological classification uses a terminal villous minimum
diameter below 80 µm. In the enlarged teaching geometry, the fetal
cut has nominal maximum profile diameters of 4.59 by 6.10 mm at Y=6.2 mm.
This is about 230–610 times the reported capillary scale across the two
axes and bounds. Several terminal profiles, the basal patch and the
spiral neck are independently enlarged. All geometric dimensions are
model dimensions. The specimen is a representative term teaching crop.

Maternal blood enters along the basal spiral inflow and surrounds the
floating villi. Their trophoblast surface faces maternal blood and lies
outside the fetal vessel lumen. The closed tissue body contains welded native basal and chorionic attachment rings.
Each ring has 88 edges shared by the villous and chamber surfaces. The colored dissection opens the registered
cotyledon crop. In the perfusion witness red denotes maternal inflow and
cyan denotes the fetus-side cast. The maternal envelope has an analytically
closed distal inflow crop and no modeled venous outlets.

{LOCAL_REASON}

## Evidence

{sources}
"""


def overlay_authorship():
    return rdf_header()+f'<{ASSET_IRI}> dct:creator "Timothy Charles Holborn" ; dct:rights "{RIGHTS}" ; dct:license <{LICENSE_IRI}> .\n'

def sparql_read(folder,vault,query):
    native_result = native(folder,["sparql","--vault",vault,"--query",query,"--format","json","--limit",1000])
    result = json.loads(native_result.stdout)
    return result.get("bindings",[])

def prepare_overlay(ontology):
    folder = package_dir()
    docs = {
        "source.vibe":overlay_vibe()[0],
        "element.n3":overlay_n3(),"element.shacl.ttl":overlay_shacl(),"element.shex":overlay_shex(),
        "partonomy-rules.n3":overlay_rules(),"authorship.n3":overlay_authorship(),
        "rights/authorship.n3":overlay_authorship(),"manifest.q42.yaml":overlay_manifest(),
        "species.md":overlay_species(),
    }
    for name,doc in docs.items():
        write_text(folder/name,doc)
    write_json(folder/"source-register.json",{
        "copyright":RIGHTS,"license":LICENSE,"licenseIri":LICENSE_IRI,
        "synth":pin(SYNTH),"ontologyReadback":ontology,
        "evidence":[{"url":url,"year":year} for url,year,_ in SOURCES],
    })
    p,f,l = f"<{NS}sectionKey>",f"<{NS}sectionLumen>",f"<{NS}plane>"
    query = f"SELECT ?section ?name ?lumen ?plane WHERE {{ ?section {p} ?name . ?section {f} ?lumen . ?section {l} ?plane . }}"
    vaults = []
    triple_query = "SELECT ?s ?p ?o WHERE { ?s ?p ?o }"
    for base in ("element",SLUG):
        vault = folder/f"{base}.q42"
        if not vault.exists():
            native(folder,["compile","--source",folder/"element.n3","--out",vault,"--format","n3"],
                   folder/f"{base}-compile.log")
        sections = sparql_read(folder,vault,query)
        assert sorted((row["?name"],row["?lumen"].strip("<>")) for row in sections) == sorted(
            (name,CAVITIES[cavity]) for name,_,cavity,_ in PLANES), sections
        vaults.append({"vault":pin(vault),"sections":sections,
                       "tripleReadback":sparql_read(folder,vault,triple_query)})
    graphs = [sorted(json.dumps(row,sort_keys=True) for row in v["tripleReadback"]) for v in vaults]
    assert graphs[0] == graphs[1], (len(graphs[0]),len(graphs[1]))
    write_json(folder/"semantic-parity.json",{
        "copyright":RIGHTS,"license":LICENSE,"licenseIri":LICENSE_IRI,
        "parity":True,"tripleCount":len(graphs[0]),"byteEqual":sha(folder/"element.q42")==sha(folder/f"{SLUG}.q42"),
        "namedSectionQuery":query,"graphs":vaults,
    })

# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
def registry():
    return [ASSET_IRI+"#uteroplacental-reference",*CAVITIES,
            *(ASSET_IRI+"#"+part for part in ("basal-decidua","chorionic-plate","villous-tree","syncytiotrophoblast"))]

def source_name(index):
    return ("maternal-intervillous-blood-space-lumen","full-wall-fetal-chorionic-villous-capillary-lumen",
            "fetal-chorionic-villous-capillary-lumen")[index]

def split_pass(index):
    folder=package_dir()/"section-sources"/source_name(index)
    vibe,entries=overlay_vibe(index)
    export=run_native_source(folder,vibe)
    output=[(f"retained/{key}",Path(key).suffix[1:],key,export/key) for key in entries]
    output.append((f"source-{index}.vibe","vibe",f"authoring/field-source-{index}.vibe",folder/"source.vibe"))
    return output

def dissection_pass():
    folder=package_dir()/"dissection-source"
    vibe,entries=dissection_source()
    export=run_native_source(folder,vibe)
    output=[(f"retained/{key}",Path(key).suffix[1:],key,export/key) for key in entries]
    output.append(("dissection.vibe","vibe","authoring/dissection.vibe",folder/"source.vibe"))
    return output

def dissection_previews():
    folder=package_dir()
    for key in ("cotyledon-open-coronal","paired-circulation-coronal","basal-attachment-coronal"):
        out=folder/"dissection-preview"/key
        out.parent.mkdir(parents=True,exist_ok=True)
        if not out.exists():
            native(folder,["preview","--asset",folder/"export"/"dissection"/f"{key}.10d","--out",out],
                   folder/f"{key}-preview.log",gpu=True)

def plane_adjudication(name):
    return (name,0,LOCAL_REASON if name=="axial-terminal-villi" else
            "Exact cardinal station through the named maternal landmark.")

def local_source_registration(leaf, local):
    def bucket(point):
        return tuple(int(value/1e-5) for value in point)

    def cyclic(face):
        return min(tuple(face[i:]+face[:i]) for i in range(3))

    global_points,global_faces,lo,hi=decoded_mesh(leaf)
    local_points,local_faces,llo,lhi=decoded_mesh(local)
    tolerance=sqrt(sum(((b-a+d-c)/65535)**2 for a,b,c,d in zip(lo,hi,llo,lhi)))+2e-8
    index=defaultdict(list)
    for i,point in enumerate(global_points):
        index[bucket(point)].append(i)
    global_surface={cyclic(list(face)) for face in global_faces}
    candidates={}
    max_nearest=0
    def crop_cap(face):
        return any(max(abs(local_points[i][1]-y) for i in face)<tolerance
                   for y in (.001*BASE_Y,.001*ROOF_Y))

    chosen_faces=[list(face) for face in local_faces if not crop_cap(face)]
    cap_faces=len(local_faces)-len(chosen_faces)
    for i in {i for face in chosen_faces for i in face}:
        point=local_points[i]
        key=bucket(point)
        matches=[]
        for slide in product((-1,0,1),repeat=3):
            for j in index.get(tuple(k+d for k,d in zip(key,slide)),()):
                distance=sqrt(sum((a-b)**2 for a,b in zip(point,global_points[j])))
                if distance<=tolerance:
                    matches.append((distance,j))
        if not matches:
            raise ValueError(f"Unregistered local wall vertex {point}")
        distance,j=min(matches)
        max_nearest=max(max_nearest,distance)
        candidates[i]=j
    remapped=[[candidates[i] for i in face] for face in chosen_faces]
    body_faces=[face for face in remapped if cyclic(face) not in global_surface]
    exact_faces=len(remapped)-len(body_faces)
    halfedges={}
    for i,(a,b,c) in enumerate(body_faces):
        halfedges.update({(a,b):(c,i),(b,c):(a,i),(c,a):(b,i)})
    paired=set()
    bounds=[]
    for i,face in enumerate(body_faces):
        if i in paired:
            continue
        for a,b in zip(face,face[1:]+face[:1]):
            other=halfedges.get((b,a))
            if other is None or other[1] in paired:
                continue
            d,j=other
            c=next(v for v in face if v not in (a,b))
            if cyclic([c,d,b]) not in global_surface or cyclic([d,c,a]) not in global_surface:
                continue
            paired.update((i,j))
            p,q,r,t=[global_points[k] for k in (a,b,c,d)]
            # Alternate diagonal triangulations of the same logical quad. A
            # common square parameter domain bounds the interpolation delta
            # by the difference between the two diagonal midpoints.
            bounds.append(.5*sqrt(sum((u+v-w-x)**2 for u,v,w,x in zip(p,q,r,t))))
            break
    return {"pass":len(paired)==len(body_faces),"identicalOrientedFaces":exact_faces,
            "facesOnAlternateDiagonals":len(paired),"unmatchedFaces":len(body_faces)-len(paired),
            "totalTissueAndLumenFaces":len(local_faces),"analyticalCropCapFaces":cap_faces,
            "largestNearestVertexResidualM":max_nearest,"combinedQuantizationBoundM":tolerance,
            "maximumAlternateDiagonalInterpolationBoundM":max(bounds,default=0)+tolerance,
            "fullSource":pin(leaf),"localSource":pin(local)}

def decoded_mesh(path):
    rows, faces, lo, hi=mesh_sections(path)
    points=[tuple(a+q*(b-a)/65535 for a,b,q in zip(lo,hi,row)) for row in rows]
    return points,faces,lo,hi

# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
def seam_evidence(asset):
    points,faces,lo,hi=decoded_mesh(asset)
    bound=sqrt(sum(((b-a)/65535)**2 for a,b in zip(lo,hi)))+2e-8
    oriented=Counter((a,b) for i,j,k in faces for a,b in ((i,j),(j,k),(k,i)))
    reports=[]
    for name,ring in zip(("basal-decidua","chorionic-plate"),(anchored_villus()[0],anchored_villus()[-1])):
        ids=[]
        errors=[]
        for a in ring:
            distance,i=min((sum((x-y)**2 for x,y in zip(a,b)),j) for j,b in enumerate(points))
            errors.append(sqrt(distance))
            ids.append(i)
        pairing=[(oriented[a,b],oriented[b,a]) for a,b in zip(ids,ids[1:]+ids[:1])]
        # Both outward normals around a shared undirected edge are represented by
        # opposed halfedges, and each face pair crosses the villous/parent seam.
        triangle_ids=defaultdict(list)
        for i,face in enumerate(faces):
            for a,b in ((face[0],face[1]),(face[1],face[2]),(face[2],face[0])):
                triangle_ids[tuple(sorted((a,b)))].append(i)
        neighbors=set(i for a,b in zip(ids,ids[1:]+ids[:1]) for i in triangle_ids[tuple(sorted((a,b)))])
        y=ring[0][1]
        fan=[]
        for a,b in zip(ids,ids[1:]+ids[:1]):
            opposite_vertices=[next(v for v in faces[i] if v not in (a,b))
                               for i in triangle_ids[tuple(sorted((a,b)))]]
            fan.append([points[v][1]-y for v in opposite_vertices])
        reports.append({"joint":name,"planeYM":y,"sourceRingM":ring,"diagonalQuantizationBoundM":bound,
                        "seamEdges":len(pairing),"balancedEdges":sum(p==(1,1) for p in pairing),
                        "incidentFaceCount":len(neighbors),"maximumRingVertexDeviationM":max(errors),
                        "nativeOppositeVertexYOffsetsM":fan,
                        "pass":len(set(ids))==len(ring) and len(neighbors)==2*len(ring)
                               and max(errors)<=bound and all(p==(1,1) for p in pairing)})
    return {"source":pin(asset),"contacts":reports,"pass":all(row["pass"] for row in reports)}


def dissection_material_evidence(export):
    reports=[]
    for key,expected in {
        "cotyledon-open-coronal":[(.32,.18,.24),(.54,.31,.36),(.86,.54,.49),(.77,.17,.24)],
        "paired-circulation-coronal":[(.32,.18,.24),(.54,.31,.36),(.86,.54,.49),(.77,.17,.24),(.08,.53,.75)],
        "basal-attachment-coronal":[(.54,.31,.36),(.86,.54,.49)],
    }.items():
        path=export/"dissection"/f"{key}.10d"
        data=path.read_bytes()
        table,count=unpack_from("<II",data,56)
        for i in range(count):
            pos,size=unpack_from("<II",data,table+24*i+4)
            if data[pos:pos+4]==b"MAT4":
                payload=data[pos:pos+size]
                break
        else:
            raise ValueError(f"No native material section: {path}")
        nmat,nranges,stride,range_stride=unpack_from("<4I",payload,8)
        records={}
        for i in range(nmat):
            material_id=unpack_from("<Q",payload,24+i*stride)[0]
            records[material_id]=tuple(round(v,3) for v in unpack_from("<4f",payload,36+i*stride))
        ranges=[unpack_from("<IIQQ",payload,24+nmat*stride+i*range_stride) for i in range(nranges)]
        report={"key":key,"source":pin(path),"materialRanges":[{"firstIndex":start,"indexCount":length,
                 "semanticIdHex":f"{semantic:016x}","baseColor":records[material]} for start,length,material,semantic in ranges]}
        report["pass"]=len(ranges)==len(expected) and all(length>0 for _,length,_,_ in ranges) and sorted(
            color[:3] for color in records.values())==sorted(expected)
        reports.append(report)
    return reports

def cut_geometry_evidence(leaf, local, reference):
    result=[]
    for key,plane,cavity,_ in PLANES:
        source=local if cavity else leaf
        contour=cut_contours(mesh_surface(source),plane)
        actual=contour["cavities"]
        row={"section":key,"source":pin(source),"plane":plane,"contours":contour}
        minimum=12 if cavity else 100
        maximum=50 if cavity else 4000
        row["pass"]=contour["openVertices"]==0 and len(actual)==1 and minimum<=actual[0]["areaMm2"]<=maximum
        result.append(row)
    key,plane,_,_=PLANES[1]
    mixed=cut_contours(mesh_surface(reference),plane)
    mixed_areas=sorted(row["areaMm2"] for row in mixed["cavities"])
    local_areas=[row["areaMm2"] for row in result[1]["contours"]["cavities"]]
    mixed["pass"]=(mixed["openVertices"]==0 and len(mixed_areas)==2 and len(local_areas)==1
                   and abs(mixed_areas[0]-local_areas[0])<.02 and mixed_areas[1]>10*local_areas[0])
    mixed.update({"section":"full-wall-"+key,"source":pin(reference),"plane":plane,
                  "reason":LOCAL_REASON})
    return result,mixed


# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
def attached_dissection():
    rows=[attached_sculpt_vibe()]
    def crop(name,mesh,origin,normal):
        rows.append(f'let {name} = capability.invoke("hypermedia.manifold.bisect_plane", '
                    f'{{mesh: {mesh}, plane_origin: {origin}, plane_normal: {normal}, clear_outer: true, fill_cap: false}});')

    # Both seam witnesses use the original native inward surfaces without any
    # duplicated overlapping hull. Their colors label the facing tissue interfaces.
    crop("outer_back","cotyledon_solid","[0,0,-0.013147]","[0,0,1]")
    crop("bowl_back","chamber_open","[0,0,0.000633]","[0,0,1]")
    crop("villus_section","villus_inward","[0,0,0.001338]","[0,0,1]")
    crop("basal_bowl","bowl_back","[0,-0.01403,0]","[0,1,0]")
    crop("basal_villus","villus_inward","[0,-0.01403,0]","[0,1,0]")
    crop("spiral_inflow","chamber_open","[0,-0.025,0]","[0,1,0]")
    entries={}
    sections={
        "cotyledon-open-coronal":[
            ("outer_back","closed-crop-outer-wall","[0.32,0.18,0.24,1]"),
            ("bowl_back","maternal-wall-interface","[0.54,0.31,0.36,1]"),
            ("villus_inward","chorionic-villous-exchange-interface","[0.86,0.54,0.49,1]"),
            ("spiral_inflow","maternal-spiral-inflow","[0.77,0.17,0.24,1]"),
        ],
        "paired-circulation-coronal":[
            ("outer_back","closed-crop-outer-wall","[0.32,0.18,0.24,1]"),
            ("bowl_back","maternal-wall-interface","[0.54,0.31,0.36,1]"),
            ("villus_section","villous-coronal-cut","[0.86,0.54,0.49,1]"),
            ("spiral_inflow","maternal-spiral-inflow","[0.77,0.17,0.24,1]"),
            ("fetal_cutter","fetal-capillary-cast","[0.08,0.53,0.75,1]"),
        ],
        "basal-attachment-coronal":[
            ("basal_bowl","basal-decidua","[0.54,0.31,0.36,1]"),
            ("basal_villus","anchoring-villus","[0.86,0.54,0.49,1]"),
        ],
    }
    for i,(key,parts) in enumerate(sections.items()):
        definition=",".join(f'{{key: "{part}", mesh: {mesh}, color: {color}, shading: "flat"}}'
                            for mesh,part,color in parts)
        rows.append(f'let dissection_{i} = capability.invoke("hypermedia.manifold.sweep_assembly_profile", '
                    f'{{title: "{key}", parts: [{definition}]}});')
        entries[f"dissection/{key}.10d"]=f"dissection_{i}.container_10d"
        entries[f"dissection/{key}.png"]=f"dissection_{i}.turntable_png"
    for i,(name,mesh) in enumerate((("maternal-blood-cast","maternal_chamber"),("fetal-capillary-cast","fetal_cutter"))):
        rows.append(compile_mesh(f"flow_cast_{i}",mesh,name))
        entries[f"dissection/{name}.10d"]=f"flow_cast_{i}"
    return file_bank(rows,entries),entries


def dissection_source():
    if ATTACH:
        return attached_dissection()
    rows=[sculpt_vibe(),difference_invoke("maternal_blood","maternal_chamber","villous_tree")]
    for name,mesh,origin,normal in (
        ("chamber_back","chamber_wall","[0,0,-0.011137]","[0,0,1]"),
        ("villous_section","villous_wall","[0,0,0.000683]","[0,0,1]"),
        ("spiral_cast","maternal_chamber","[0,-0.021213,0]","[0,1,0]"),
    ):
        rows.append(f'let {name} = capability.invoke("hypermedia.manifold.bisect_plane", '
                    f'{{mesh: {mesh}, plane_origin: {origin}, plane_normal: {normal}, clear_outer: true, fill_cap: false}});')
    entries={}
    views = {
        "cotyledon-open-coronal": [
            ("chamber_back","registered-cotyledon-crop","[0.48,0.27,0.30,1]"),
            ("villous_wall","chorionic-villous-exchange-surface","[0.82,0.42,0.40,1]"),
            ("spiral_cast","maternal-spiral-inflow","[0.74,0.16,0.20,1]"),
        ],
        "paired-circulation-coronal": [
            ("chamber_back","registered-cotyledon-crop","[0.48,0.27,0.30,1]"),
            ("villous_section","registered-cut-villous-tissue","[0.82,0.42,0.40,1]"),
            ("spiral_cast","maternal-spiral-inflow","[0.74,0.16,0.20,1]"),
            ("fetal_cutter","fetal-capillary-cast","[0.10,0.53,0.74,1]"),
        ],
    }
    for i,(key,parts) in enumerate(views.items()):
        definition=",".join(f'{{key: "{part}", mesh: {mesh}, color: {color}, shading: "flat"}}'
                            for mesh,part,color in parts)
        rows.append(f'let scene_{i} = capability.invoke("hypermedia.manifold.sweep_assembly_profile", '
                    f'{{title: "{key}", parts: [{definition}]}});')
        entries[f"dissection/{key}.10d"]=f"scene_{i}.container_10d"
        entries[f"dissection/{key}.png"]=f"scene_{i}.turntable_png"
    rows.append(compile_mesh("maternal_cast","maternal_blood","maternal-blood-cast"))
    entries["dissection/maternal-blood-cast.10d"]="maternal_cast"
    rows.append(compile_mesh("fetal_capillary_cast","fetal_cutter","fetal-capillary-cast"))
    entries["dissection/fetal-capillary-cast.10d"]="fetal_capillary_cast"
    return file_bank(rows,entries),entries


def produce_overlay():
    folder = package_dir()
    hmc = folder/f"{SLUG}.hmc"
    export = folder/"export"
    leaf,field = export/f"{SLUG}.10d",export/f"{SLUG}.sdfb"
    if hmc.is_file():
        return identity_from_10d(leaf),leaf,field,hmc
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs=[pool.submit(split_pass,i) for i in range(3)]
        jobs.append(pool.submit(dissection_pass))
        retained=[row for job in jobs for row in job.result()]
    bindings=[(filename,kind,key,folder/filename) for filename,kind,key in OVERLAY_INPUTS]
    bindings+=retained
    rows = [f'{{key: "{key}", kind: "{kind}", input: "{input_key}"}}' for input_key,kind,key,_ in bindings]
    pack = folder/"repack.vibe"
    write_text(pack,HEADER.replace("# ","// ")+"let mut asset = {files: [\n"+",\n".join(rows)+"\n]};\n")
    preflight(pack.read_text(encoding="utf-8"))
    args = ["produce","--profile","files","--quality-profile","production16",
            "--source",pack,"--out",hmc,"--export-dir",export,"--present",folder/f"{SLUG}.html"]
    for key, kind, source in dict.fromkeys((key,kind,source) for key,kind,_,source in bindings):
        args += ["--input",key,kind,source]
    native(folder,args,folder/"repack.log")
    return identity_from_10d(leaf),leaf,field,hmc



def read_cbor(stream):
    # QBDL v1 writes a definite-length CBOR footer.
    def take(count):
        data = stream.read(count)
        if len(data) != count:
            raise ValueError("Truncated CBOR footer")
        return data

    header = take(1)[0]
    kind, extra = divmod(header, 32)
    if extra >= 28:
        raise ValueError("Unsupported CBOR header")
    value = extra if extra < 24 else int.from_bytes(take(1 << (extra - 24)), "big")
    if kind == 0:
        return value
    if kind == 1:
        return -1 - value
    if kind == 2:
        return take(value)
    if kind == 3:
        return take(value).decode("utf-8")
    if kind == 4:
        return [read_cbor(stream) for _ in range(value)]
    if kind == 5:
        return {read_cbor(stream): read_cbor(stream) for _ in range(value)}
    if kind == 7 and extra in (20, 21, 22):
        return {20: False, 21: True, 22: None}[extra]
    raise ValueError("Unsupported CBOR type in package index")


def verify_hmc_members(bundle, export, names):
    """Verify native bundle contents against their indexed and exported bytes."""
    verified = {}
    with bundle.open("rb") as stream:
        header = stream.read(64)
        version, flags, count, start, size, total = unpack_from("<HHIQQQ", header, 4)
        if header[:4] != b"QBDL" or version != 1 or total != bundle.stat().st_size or start+size != total:
            raise RuntimeError(f"Invalid QBDL bundle structure: {bundle}")
        stream.seek(start)
        index = io.BytesIO(stream.read(size))
        rows = read_cbor(index)
        entries = {row["key"]:row for row in rows}
        if count != len(entries) or index.tell() != size:
            raise RuntimeError(f"Invalid QBDL member index: {bundle}")
        for name in names:
            key = "outputs/" + name
            row = entries[key]
            offset,length = row["offset"],row["length"]
            if offset < 64 or offset%(4096 if flags & 1 else 64) or offset+length > start:
                raise RuntimeError(f"Invalid QBDL member extent: {key}")
            stream.seek(offset)
            data = stream.read(length)
            digest = sha256(data).hexdigest()
            if digest != bytes(row["sha256"]).hex() or digest != sha(export/name):
                raise RuntimeError(f"QBDL member digest mismatch: {key}")
            verified[key] = digest
    return verified


def mesh_sections(path):
    """Read canonical quantized vertices and the native index buffer."""
    data = path.read_bytes()
    table, count = unpack_from("<II",data,56)
    start, length = next(
        unpack_from("<II", data, table+24*i+4) for i in range(count)
        if data[table+24*i] == 1
    )
    mesh = data[start:start+length]
    flags, verts, tris = unpack_from("<H2xII",mesh,0)
    positions = [unpack_from("<3H",mesh,40+6*i) for i in range(verts)]
    face_format = "<3H" if flags & 1 else "<3I"
    width = 6 if flags & 1 else 12
    faces = [unpack_from(face_format,mesh,40+6*verts+width*j) for j in range(tris)]
    mins = unpack_from("<3f",mesh,12)
    maxs = unpack_from("<3f",mesh,24)
    return positions, faces, mins, maxs

def reopen_overlay():
    heartbeat()
    folder = package_dir()
    hmc = folder / f"{SLUG}.hmc"
    strict = folder / "strict" / f"{SLUG}.hmc"
    export = folder / "strict" / "export"
    present = folder / "strict" / f"{SLUG}.html"
    strict.parent.mkdir(exist_ok=True)
    if not strict.exists():
        if export.exists() or present.exists():
            raise SystemExit(f"create-only refuse {strict} or {export} or {present}")
        native(
            folder,
            ["produce", "--reopen", hmc, "--out", strict, "--export-dir", export, "--present", present],
            folder / f"{RUN}-reopen.log",
            timeout=1800,
            gpu=True,
        )
    return sha(hmc) == sha(strict), strict

def preview_overlay():
    heartbeat()
    folder = package_dir()
    out = folder / "preview"
    leaf = folder / "export" / f"{SLUG}.10d"
    if out.exists():
        return out
    native(
        folder,
        [
            "preview",
            "--asset",
            leaf,
            "--out",
            out,
            "--hmc",
            folder / f"{SLUG}.hmc",
            "--asset-key",
            f"outputs/{SLUG}.10d",
        ],
        folder / f"{RUN}-preview.log",
        timeout=900,
        gpu=True,
    )
    return out

def verify_overlay():
    folder = package_dir()
    log = folder / f"{RUN}-verify.log"
    native(folder, ["verify-outputs", folder / "export"], log, timeout=180, check=False)
    return log

# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
def validate_overlay(leaf):
    folder=package_dir()
    _,_,lower,upper=mesh_sections(leaf)
    extent=upper[1]-lower[1]
    data,shapes=folder/"element.n3",folder/"element.shacl.ttl"
    manifest=folder/"manifest.q42.yaml"
    strata=dict(re.findall(r"^  (L[0-6]): (.+)$",manifest.read_text(encoding="utf-8"),re.M))
    leaf_ref={"source_id":ASSET_IRI,"kind":"q42_assertion"}
    rig=section_bytes(leaf,0x10)
    joints=unpack_from("<H",rig,8)[0]
    def unknown(name,reason,unit):
        return {"name":name,"value":{"status":"unknown","reason":reason},
                "qudt_unit":f"http://qudt.org/vocab/unit/{unit}","claim_basis":"Unknown"}
    fields=[
        {"name":"height_or_length_m","value":extent,"qudt_unit":"http://qudt.org/vocab/unit/M",
         "claim_basis":"Derived","references":[leaf_ref]},
        unknown("body_mass_kg","No donor mass is attributed to this teaching patch.","KiloGM"),
        unknown("cortical_bmd_g_cm3","No cortical bone or donor measurement is represented.","GM-PER-CentiM3"),
        {"name":"kinematic_solver_regime","value":{"encoded":0,"joints":joints},
         "claim_basis":"Derived","references":[leaf_ref]},
        {"name":"joint_swing_twist_limits","value":{"uteroplacentalRigLimitsRad":list(unpack_from("<4f",rig,32+3*64+16)),
         "scope":"Static modeled registration and teaching limits"},"qudt_unit":"http://qudt.org/vocab/unit/RAD",
         "claim_basis":"ModelAssumption","references":[leaf_ref]},
        {"name":"musculotendon_actuation_pathways","value":{"status":"inapplicable","reason":"Static uteroplacental teaching registration.",
         "encodedPathways":unpack_from("<H",rig,14)[0]},"claim_basis":"Described","references":[leaf_ref]},
        {"name":"multiscale_strata_l0_l6","value":strata,"claim_basis":"Derived","references":[leaf_ref]},
    ]
    ledger=folder/"model-parameter-ledger.json"
    write_json(ledger,{"copyright":RIGHTS,"license":LICENSE,"licenseIri":LICENSE_IRI,
                       "subjectClass":"HumanAnatomy","heightScope":"Measured native cotyledon teaching model extent",
                       "bindings":[pin(p) for p in (leaf,data,shapes,manifest)],"fields":fields})
    arguments={"subject_class":"HumanAnatomy","asset_10d_path":str(leaf),"fields":fields,
               "data_ttl":data.read_text(encoding="utf-8"),"shapes_ttl":shapes.read_text(encoding="utf-8")}
    messages=[
        {"jsonrpc":"2.0","id":1,"method":"initialize","params":{
            "protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"placental-author","version":"1"}}},
        {"jsonrpc":"2.0","method":"notifications/initialized"},
        {"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"synth_validate_model","arguments":arguments}},
    ]
    pin(SYNTH,SYNTH_SHA)
    env=dict(os.environ,SYNTH_INPUT_ROOT=r"C:\github",SYNTH_OUTPUT_ROOT=str(HERE))
    result=subprocess.run([str(SYNTH),"mcp"],cwd=HERE,env=env,input="\n".join(map(json.dumps,messages))+"\n",
                          capture_output=True,encoding="utf-8",timeout=180,check=True)
    row=next(item for line in result.stdout.splitlines() if line.startswith("{")
             if (item:=json.loads(line)).get("id")==2)
    response=row["result"]
    content=response.get("structuredContent") or json.loads(response["content"][0]["text"])
    receipt=folder/"native-model-validation.json"
    write_json(receipt,{"copyright":RIGHTS,"license":LICENSE,"licenseIri":LICENSE_IRI,
                        "parameterLedger":pin(ledger),"nativeValidation":content})
    assert content["status"]=="pass" and content["populated_required"]==7 and content["shacl_extension_validation"]["conforms"],content["qudt_and_citation_violations"]
    return receipt

def cut_contours(surface, plane):
    """Measure closed cavity contours in the native triangle surface."""
    pivot = max(range(3), key=lambda axis: abs(plane[axis]))
    axes = [axis for axis in range(3) if axis != pivot]
    graph = defaultdict(set)
    for triangle in surface:
        values = [sum(p[i]*plane[i] for i in range(3)) + plane[3] for p in triangle]
        hits = set()
        for i in range(3):
            j = (i + 1) % 3
            if (values[i] < 0) == (values[j] < 0):
                continue
            t = values[i] / (values[i] - values[j])
            hits.add(tuple(round((triangle[i][axis] + t*(triangle[j][axis] - triangle[i][axis])) * 1e8)
                           for axis in axes))
        if len(hits) == 2:
            first, second = hits
            graph[first].add(second)
            graph[second].add(first)
    remaining = set(graph)
    loops = []
    open_vertices = sum(len(neighbors) != 2 for neighbors in graph.values())
    while remaining:
        first = min(remaining)
        stack, component = [first], {first}
        while stack:
            point = stack.pop()
            unseen = graph[point] - component
            component.update(unseen)
            stack.extend(unseen)
        remaining.difference_update(component)
        if len(component) < 3 or any(len(graph[point]) != 2 for point in component):
            continue
        points, visited = [first], {first}
        previous, point = first, min(graph[first])
        while point not in visited:
            points.append(point)
            visited.add(point)
            following, = graph[point] - {previous}
            previous, point = point, following
        if point != first or visited != component:
            raise ValueError("Closed mesh section failed to trace a simple polygon")
        pairs = list(zip(points, points[1:] + points[:1]))
        moments = [(a[0]*b[1]-a[1]*b[0], a, b) for a, b in pairs]
        twice_area = sum(c for c, _, _ in moments)
        if abs(twice_area) < 1:
            continue
        xyz = [0.0, 0.0, 0.0]
        for k, axis in enumerate(axes):
            xyz[axis] = sum(c*(a[k]+b[k]) for c, a, b in moments) * 1e-8 / (3*twice_area)
        xyz[pivot] = -(plane[3] + sum(plane[axis]*xyz[axis] for axis in axes)) / plane[pivot]
        area = abs(twice_area) * 0.5 * 1e-10 / abs(plane[pivot])
        loops.append((points, {"centroidM": xyz, "areaMm2": area}))

    def contains(polygon, point):
        x, y = point
        inside = False
        for p, q in zip(polygon, polygon[1:] + polygon[:1]):
            if (p[1] > y) != (q[1] > y):
                inside ^= x < p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1])
        return inside

    cavities = [meta for polygon, meta in loops
                if sum(contains(outer, polygon[0]) for outer, other in loops
                       if other["areaMm2"] > meta["areaMm2"]) % 2]
    return {"openVertices": open_vertices, "wallAndCavityContourCount": len(loops), "cavities": cavities}
def cavity_iri_gate(leaf, run):
    folder = package_dir()
    string_bytes = section_bytes(leaf,8)
    assert string_bytes.startswith(b"CBLD"), "Missing canonical semantic string table"
    iri_hits = {iri:iri.encode("utf-8") in string_bytes for iri in CAVITIES}
    sections = []
    for name,plane,index,label in PLANES:
        path = folder/"export"/"sections"/f"{name}.json"
        doc = json.loads(path.read_text(encoding="utf-8"))
        source = folder/"export"/f"{NAMED_CAVITY_FRAGMENTS[index][1:]}.10d"
        wall_count = doc.get("cut_wall_triangles",0)
        lumen_count = doc.get("lumen_triangles",0)
        picks = [group for group in doc["pick_groups"] if group["surface_region"] == 2]
        sections.append({
            "key":name,"path":path.as_posix(),"displayLabel":label,"plane_abcd":doc["plane_abcd"],
            "offsetM":plane[3],"rosterSection":plane_adjudication(name)[0],
            "angleDegrees":plane_adjudication(name)[1],"reason":plane_adjudication(name)[2],
            "expectedLumenIri":CAVITIES[index],"source":pin(source),"sourceShaBound":doc["source_sha256"] == sha(source),
            "wall_triangles":wall_count,"lumen_triangles":lumen_count,"lumenPicks":picks,
            "pass":wall_count>=200 and lumen_count>=350 and len(picks)==1
                   and picks[0]["iri"]==CAVITIES[index] and doc["source_sha256"]==sha(source)
                   and all(abs(x-y)<1e-8 for x,y in zip(plane,doc["plane_abcd"])),
        })
    return {"primary10dFullIris":iri_hits,"sections":sections,
            "pass":all(iri_hits.values()) and all(s["pass"] for s in sections)}

def mesh_surface(path):
    quantized,faces,lo,hi = mesh_sections(path)
    points = [tuple(a+(b-a)*q/65535 for q,a,b in zip(p,lo,hi)) for p in quantized]
    return [tuple(points[i] for i in tri) for tri in faces]

def topology_probe(path, expected_negative=0, expected_positive=1):
    vertices,faces,lo,hi = mesh_sections(path)
    counts = Counter()
    signs = Counter()
    adjacent = defaultdict(set)
    degenerate = 0
    for f in faces:
        triangle = [vertices[i] for i in f]
        if len(set(triangle))<3:
            degenerate += 1
            continue
        for a,b in zip(triangle,triangle[1:]+triangle[:1]):
            edge = tuple(sorted((a,b)))
            counts[edge] += 1
            signs[edge] += 1 if a<b else -1
            adjacent[a].add(b)
            adjacent[b].add(a)
    unseen = set(adjacent)
    components = []
    lookup = {}
    while unseen:
        root = unseen.pop()
        stack = [root]
        component = [root]
        index = len(components)
        lookup[root] = index
        while stack:
            point=stack.pop()
            fresh = adjacent[point]&unseen
            stack.extend(fresh)
            component.extend(fresh)
            lookup.update((p,index) for p in fresh)
            unseen.difference_update(fresh)
        bounds = [[lo[a]+(hi[a]-lo[a])*func(q[a] for q in component)/65535 for a in range(3)]
                  for func in (min,max)]
        components.append({"vertices":len(component),"boundsM":bounds,"signedVolumeMm3":0.0,
                           "openEdges":0,"nonmanifoldEdges":0,"windingDefects":0})
    for (a,b),count in counts.items():
        comp = components[lookup[a]]
        comp["openEdges"] += count==1
        comp["nonmanifoldEdges"] += count>2
        comp["windingDefects"] += signs[(a,b)]!=0
    for a,b,c in mesh_surface(path):
        q = tuple(round((v-u)*65535/(w-u)) for v,u,w in zip(a,lo,hi))
        cross = (b[1]*c[2]-b[2]*c[1], b[2]*c[0]-b[0]*c[2], b[0]*c[1]-b[1]*c[0])
        components[lookup[q]]["signedVolumeMm3"] += 1e9*sum(x*y for x,y in zip(a,cross))/6
    negative = sum(c["signedVolumeMm3"]<0 for c in components)
    strict = len(components)==expected_positive+expected_negative and negative==expected_negative and degenerate==0 and all(
        not(c["openEdges"] or c["nonmanifoldEdges"] or c["windingDefects"]) for c in components)
    return {"triangles":len(faces),"degenerateTriangles":degenerate,"components":components,
            "negativeComponents":negative,"pass":strict}

def field_probe(field, local=False):
    raw = field.read_bytes()
    version, encoding, count = unpack_from("<HBxI",raw,4)
    assert raw[:4]==b"SDFB" and version in (2,3) and encoding==1
    origin = unpack_from("<3f",raw,12)
    spacing = unpack_from("<3f",raw,24)
    scale = unpack_from("<f",raw,36)[0]
    size = tuple(8*n for n in unpack_from("<3I",raw,40))
    stride = (len(raw)-64)//count
    levels = defaultdict(dict)
    for i in range(count):
        start = 64+i*stride
        x,y,z,level = unpack_from("<IIIB",raw,start)
        for j,val in enumerate(unpack_from("<512h",raw,start+64)):
            levels[level][(x*8+j%8,y*8+j//8%8,z*8+j//64)] = val*scale
    top = max(levels)
    factor = 2**top
    spacing = tuple(value/factor for value in spacing)
    size = tuple((count-1)*factor+1 for count in size)
    def distance(cell,level=top):
        if level==0:
            return levels[0].get(cell,32767*scale)
        exact = levels[level].get(cell)
        if exact is not None:
            return exact
        weights = [[(v//2,1)] if v%2==0 else [(v//2,.5),(v//2+1,.5)] for v in cell]
        return sum(wx*wy*wz*distance((x,y,z),level-1) for (x,wx),(y,wy),(z,wz) in product(*weights))
    def positive(cell):
        return distance(cell)>0
    regions = {
        "fetal": [(8.4,6.2,.4),(8.35,5.615,.64),(8.5,7.5,-.14)],
    }
    if not local:
        regions["maternal"]=[(-22,-30,3),(-22,-25,5),(-18,-20,5),(-20,-10,5),(-20,0,5),(-20,10,5)]
    def axis_anchor(y):
        x,z=stem_axis(min(ROOF_Y,max(BASE_Y,y)))
        return x,y,z
    tissue_stations=[axis_anchor(y) for y in range(-20,25)] if local else [
        axis_anchor(y) for y in range(-25,29)]
    tissue=[]
    for anchor in tissue_stations:
        cell=tuple(round((p*.001-o)/d) for p,o,d in zip(anchor,origin,spacing))
        tissue.append({"pointMm":anchor,"signedDistanceM":distance(cell)})
    offsets = tuple(d for mask in product((0,1),repeat=3) if any(mask)
                    for d in (mask,tuple(-x for x in mask)))
    groups = {}
    voxel_sets = []
    for name,anchors in regions.items():
        cells = [tuple(round((p*.001-o)/d) for p,o,d in zip(anchor,origin,spacing)) for anchor in anchors]
        seed = cells[0]
        queue = deque([seed]) if positive(seed) else deque()
        visited = set(queue)
        exterior = False
        while queue:
            cell=queue.popleft()
            if any(v<=0 or v>=n-1 for v,n in zip(cell,size)):
                exterior=True
                break
            for offset in offsets:
                trial=tuple(v+delta for v,delta in zip(cell,offset))
                if trial not in visited and positive(trial):
                    visited.add(trial)
                    queue.append(trial)
        checks = [{"pointMm":p,"cell":c,"signedDistanceM":distance(c),"connected":c in visited}
                  for p,c in zip(anchors,cells)]
        groups[name] = {"seed":seed,"samples":checks,"voxels":len(visited),"exteriorConnection":exterior,
                        "pass":not exterior and all(row["connected"] for row in checks)}
        voxel_sets.append(visited)
    separate = all(not a.intersection(b) for i,a in enumerate(voxel_sets) for b in voxel_sets[:i])
    if not local:
        assert max(row["signedDistanceM"] for row in tissue)<0, tissue
    return {"field":pin(field),"originM":origin,"dimensions":size,"neighborCount":len(offsets),"spacingM":spacing,"refinementLevel":top,"separateRegions":separate,"regions":groups,"tissueAttachmentStations":tissue,"pass":separate and all(row["pass"] for row in groups.values())}

# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
def write_handoff(meta, leaf, field, hmc, match, strict, preview, verify_log, cuts, receipt, cavity_gate):
    folder=package_dir()
    paths=[Path(__file__),HERE/"sculpt.py",HERE/"attachment.py",leaf,field,hmc,strict,receipt,verify_log,
           folder/"semantic-parity.json",folder/"source-register.json",
           folder/"model-parameter-ledger.json",folder/"native-model-validation.json",
           folder/"hmc-member-sha256.json",folder/"skl2-cavity-children.json",folder/"repack.vibe"]
    paths.extend(folder/name for name,_,_ in OVERLAY_INPUTS)
    paths.extend(preview.glob("*-view-assumed.png"))
    for directory in ("section-sources","dissection-source","dissection-preview","geometry-probe"):
        paths.extend(p for p in (folder/directory).rglob("*") if p.is_file() and p.suffix!=".lock")
    for out in ("sections","diagnostics","dissection"):
        paths.extend(p for p in (folder/"export"/out).rglob("*") if p.is_file())
    for key in map(source_name,range(3)):
        paths.extend(folder/"export"/f"{key}.{ext}" for ext in ("10d","sdfb"))
    write_json(HERE/"producer-handoff.json",{
        "copyright":RIGHTS,"license":LICENSE,"licenseIri":LICENSE_IRI,
        "job":JOB,"assetId":ASSET_IRI,"producer":PRODUCER,"candidateRun":RUN,
        "memberKey":f"outputs/{SLUG}.10d","reopenMatch":match,"identity":meta,
        "sections":cuts,"cavityIriGate":cavity_gate,
        "observations":[MODEL_LIMIT,LOCAL_REASON,
                        "The two full-wall signed grids preserve separated fetal and maternal compartments. "
                        "Maternal inflow landmarks share the same positive component as the intervillous landmarks.",
                        "The exact horizontal cut carries the fetal pick from the retained isolated villous seal. "
                        "The same full-wall plane retains both compartment contours as a diagnostic control. Alternating loft quad diagonals have a bounded interpolation difference; two local terminal caps close the isolated source beyond the section.",
                        "Registered colored views expose the villous tissue and the fitted fetal capillary cast separately.",
                        "The crop is a term-stage anatomical teaching hypothesis with no clinical approval."],
        "artifacts":[pin(p.resolve()) for p in dict.fromkeys(paths)],
    })

def main():
    folder=package_dir()
    prepare_overlay(confirm_identity())
    meta,leaf,field,hmc=produce_overlay()
    guard=cavity_iri_gate(leaf,RUN)
    verify_skl2_children(leaf)
    match,strict=reopen_overlay()
    preview=preview_overlay()
    dissection_previews()
    bundle_binding(hmc,strict)
    verify_log=verify_overlay()
    validate_log=validate_overlay(leaf)
    sources=[folder/"export"/f"{source_name(i)}.10d" for i in range(3)]
    mesh_hashes=[sha256(section_bytes(p,1)).hexdigest() for p in [leaf,*sources[:2]]]
    geometry=topology_probe(leaf,expected_negative=2,expected_positive=1)
    local_geometry=topology_probe(sources[2],expected_negative=1,expected_positive=1)
    registration=local_source_registration(leaf,sources[2])
    seams=seam_evidence(leaf)
    materials=dissection_material_evidence(folder/"export")
    sections,mixed=cut_geometry_evidence(leaf,sources[2],sources[1])
    field_checks=[field_probe(folder/"export"/f"{source_name(i)}.sdfb",local=i==2) for i in range(3)]
    receipt=folder/"verification.json"
    write_json(receipt,{"copyright":RIGHTS,"license":LICENSE,"licenseIri":LICENSE_IRI,
        "identity":meta,"cavityIriGate":guard,"byteEqualInlineWallMesh":len(set(mesh_hashes))==1,
        "inlineMeshSha256":mesh_hashes,"topology":geometry,"localTopology":local_geometry,
        "sectionSourceRegistration":registration,"attachmentSeams":seams,"registeredDissectionMaterials":materials,"contours":sections,"fullAxialControl":mixed,
        "nativeSignedField":field_checks,
        "fieldRecipes":[{"source":key,"resolution":56 if i==0 else 48,"paddingM":.003,"bandVoxels":4}
                        for i,key in enumerate(map(source_name,range(3)))],
        "strictReopen":match,"nativeOutputVerify":pin(verify_log),"nativeModelValidate":pin(validate_log),
    })
    assert match and guard["pass"] and len(set(mesh_hashes))==1,(match,guard,mesh_hashes)
    assert meta["mesh_triangle_count"]>=4500 and all(meta[k] for k in ("has_holo","has_sdfb","has_cbld","has_skl2")) and not meta["has_aref"]
    assert geometry["pass"] and local_geometry["pass"] and registration["pass"] and seams["pass"] and all(row["pass"] for row in materials),(geometry,local_geometry,registration,materials)
    assert all(s["pass"] for s in sections) and mixed["pass"],(sections,mixed)
    assert all(s["pass"] for s in field_checks),field_checks
    if RUN=="canonical":
        write_handoff(meta,leaf,field,hmc,match,strict,preview,verify_log,guard["sections"],receipt,guard)


def verify_skl2_children(leaf):
    payload=section_bytes(leaf,0x10)
    assert payload[:4]==b"SKL2" and unpack_from("<HxxH",payload,4)==(2,len(registry()))
    irises=registry()
    records=[]
    for i,(iri,expected_parent) in enumerate(zip(irises,(65535,*([0]*(len(irises)-1))))):
        offset=32+64*i
        found_id,parent=unpack_from("<QH",payload,offset)
        expected_id=0xcbf29ce484222325
        for octet in iri.encode("utf-8"):
            expected_id=((expected_id^octet)*0x100000001b3) & ((1<<64)-1)
        expected_id &= (1<<60)-1
        assert (found_id,parent)==(expected_id,expected_parent)
        records.append({"iri":iri,"parentIndex":parent,"semanticHash":f"{found_id:016x}",
                        "swingTwistRad":unpack_from("<4f",payload,offset+16)})
    write_json(package_dir()/"skl2-cavity-children.json",
               {"copyright":RIGHTS,"license":LICENSE,"licenseIri":LICENSE_IRI,
                "source":pin(leaf),"children":records,"pass":True})

def bundle_binding(hmc,strict):
    folder=package_dir()
    exported=folder/"export"
    names=[f"{SLUG}.10d",f"{SLUG}.sdfb","semantics/element.q42",f"semantics/{SLUG}.q42"]
    for group in ("sections","diagnostics"):
        names.extend(p.relative_to(exported).as_posix() for p in (exported/group).glob("*.json"))
    for key in map(source_name,range(3)):
        names.extend(f"{key}.{ext}" for ext in ("10d","sdfb"))
    names.extend(p.relative_to(exported).as_posix() for p in (exported/"dissection").glob("*"))
    main=verify_hmc_members(hmc,exported,names)
    replay=verify_hmc_members(strict,folder/"strict"/"export",names)
    assert main==replay
    fields={}
    for key in (SLUG,*map(source_name,range(3))):
        embedded=section_bytes(exported/f"{key}.10d",0x18)
        external=(exported/f"{key}.sdfb").read_bytes()
        assert embedded==external
        fields[key]=sha256(embedded).hexdigest()
    write_json(folder/"hmc-member-sha256.json",{"copyright":RIGHTS,"license":LICENSE,"licenseIri":LICENSE_IRI,
                "hmc":pin(hmc),"strict":pin(strict),"bundleAndExportedMembers":main,"replayedMembers":replay,
                "embeddedSdfbSha256":fields,"pass":True})

def section_bytes(path, want):
    data = path.read_bytes()
    table,count = unpack_from("<II",data,56)
    for i in range(count):
        row = table+24*i
        if data[row]==want:
            pos,size=unpack_from("<II",data,row+4)
            return data[pos:pos+size]
    raise ValueError(f"Missing 10D section {want}")


if __name__ == "__main__":
    probe() if "--probe" in sys.argv else main()
