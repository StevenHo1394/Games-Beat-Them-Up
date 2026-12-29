void main()
{
    int in_select = openborvariant("in_selectscreen");
    int in_level = openborvariant("in_level");
    int in_title = openborvariant("in_titlescreen");
    int elapsed = openborvariant("elapsed_time");
    int confirmed;
    int sfx;
    int ready_end;
    int rem;
    int hres;
    int vres;
    int tx;
    int ty;

    if(in_title)
    {
        setglobalvar("select_confirmed", 0);
        setglobalvar("ready_end", 0);
        return;
    }

    confirmed = getglobalvar("select_confirmed");
    ready_end = getglobalvar("ready_end");

    if(in_select)
    {
        if(confirmed == NULL() || confirmed == 0)
        {
            if(!playerkeys(0, 1, "esc") &&
               (playerkeys(0, 1, "start") ||
                playerkeys(0, 1, "attack") ||
                playerkeys(0, 1, "attack2") ||
                playerkeys(0, 1, "jump")))
            {
                setglobalvar("select_confirmed", 1);
                sfx = loadsample("data/sounds/ready.wav");
                if(sfx >= 0)
                {
                    playsample(sfx, 0, 120, 120, 100, 0);
                }
                ready_end = elapsed + 440;
                setglobalvar("ready_end", ready_end);
            }
        }
    }
    else if(!in_level && (confirmed == NULL() || confirmed == 0))
    {
        setglobalvar("ready_end", 0);
        return;
    }

    ready_end = getglobalvar("ready_end");
    if(ready_end != NULL() && ready_end > 0)
    {
        if(elapsed < ready_end)
        {
            rem = ready_end - elapsed;
            if(rem > 100 || ((rem / 10) % 2) == 0)
            {
                hres = openborvariant("hresolution");
                vres = openborvariant("vresolution");
                tx = (hres - strwidth("READY", 3)) / 2;
                ty = (vres - 16) / 2;
                drawstring(tx, ty, 3, "READY", 1000000);
            }
        }
        else
        {
            setglobalvar("ready_end", 0);
            setglobalvar("select_confirmed", 0);
        }
    }
}
