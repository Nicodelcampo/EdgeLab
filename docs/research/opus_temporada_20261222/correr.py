import runpy,sys,traceback
for f in sys.argv[1:]:
    print("#####",f,flush=True)
    try: runpy.run_path(f,run_name="__main__")
    except Exception: traceback.print_exc()
