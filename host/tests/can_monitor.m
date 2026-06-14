dbcFile = canDatabase('C:\Users\Noel\automotive-hil-sim\docs\window_lift.dbc');
rxCh = canChannel('MathWorks', 'Virtual 1', 2);
rxCh.Database = dbcFile;
start(rxCh);

pause(5);
msgs = receive(rxCh, Inf, 'OutputFormat', 'timetable');
stop(rxCh);

for i = 1:height(msgs)
    sig = msgs.Signals{i};
    fprintf('t=%.2f  pos=%.1f  speed=%d  dir=%d  current=%.2f\n', ...
        seconds(msgs.Time(i)), sig.position, sig.motor_speed, sig.motor_dir, sig.current);
end